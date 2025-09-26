from typing import List, Dict, Any
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics.pairwise import cosine_similarity
from datetime import datetime, timedelta

from .models import User, Course, UserCourse, Preference
from sqlalchemy.orm import Session


LEARNING_STYLE_TO_INT = {"visual": 0, "auditory": 1, "reading": 2, "kinesthetic": 3}
YEAR_TO_INT = {"Freshman": 0, "Sophomore": 1, "Junior": 2, "Senior": 3, "Graduate": 4}


def _flatten_availability(av):
	"""Convert 7x24 availability matrix to flattened array."""
	try:
		arr = np.array(av, dtype=int)
		return arr.reshape(-1)
	except Exception:
		return np.zeros(7 * 24, dtype=int)


def _user_feature_vector(user: User, pref: Preference, course: Course) -> np.ndarray:
	"""Create a comprehensive feature vector for user matching."""
	# Availability features (168 dimensions)
	availability = _flatten_availability(pref.availability or [[0]*24 for _ in range(7)])
	
	# Learning style features (4 dimensions)
	style = LEARNING_STYLE_TO_INT.get((pref.learning_style or "visual"), 0)
	style_vec = np.zeros(4)
	style_vec[style] = 1
	
	# Academic year features (5 dimensions)
	year = YEAR_TO_INT.get((user.year or "Freshman"), 0)
	year_vec = np.zeros(5)
	year_vec[year] = 1
	
	# Major similarity (simplified - could be enhanced with actual major matching)
	major_vec = np.array([1 if user.major else 0])  # Binary: has major or not
	
	# Course-specific features (could be enhanced)
	course_vec = np.array([1])  # Placeholder for course-specific features
	
	return np.concatenate([availability, style_vec, year_vec, major_vec, course_vec])


def _calculate_compatibility_score(user1_features: np.ndarray, user2_features: np.ndarray) -> float:
	"""Calculate compatibility score between two users."""
	# Weighted similarity based on different feature types
	availability_sim = np.cosine_similarity([user1_features[:168]], [user2_features[:168]])[0][0]
	style_sim = np.cosine_similarity([user1_features[168:172]], [user2_features[168:172]])[0][0]
	year_sim = np.cosine_similarity([user1_features[172:177]], [user2_features[172:177]])[0][0]
	
	# Weighted combination
	compatibility = 0.5 * availability_sim + 0.3 * style_sim + 0.2 * year_sim
	return compatibility


def _suggest_times(prefs: List[Preference]) -> List[Any]:
	"""Suggest optimal meeting times based on group availability."""
	if not prefs:
		return []
	
	grids = [np.array(p.availability or [[0]*24 for _ in range(7)], dtype=int) for p in prefs]
	sum_grid = np.sum(grids, axis=0)
	
	# Find top 5 time slots with highest availability
	flat_indices = np.argsort(sum_grid, axis=None)[::-1][:5]
	best = np.unravel_index(flat_indices, sum_grid.shape)
	
	suggestions = []
	days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
	
	for d, h in zip(best[0], best[1]):
		score = int(sum_grid[d, h])
		if score > 0:  # Only suggest times when at least one person is available
			suggestions.append({
				"day": int(d),
				"day_name": days[d],
				"hour": int(h),
				"time": f"{h:02d}:00",
				"score": score,
				"members_available": score
			})
	
	return suggestions


def _form_groups_advanced(users: List[User], prefs_map: Dict[int, Preference], course: Course) -> List[Dict]:
	"""Advanced group formation using compatibility scoring."""
	if len(users) < 2:
		return []
	
	# Create feature vectors for all users
	user_features = {}
	valid_users = []
	
	for user in users:
		pref = prefs_map.get(user.id)
		if pref:
			user_features[user.id] = _user_feature_vector(user, pref, course)
			valid_users.append(user)
	
	if len(valid_users) < 2:
		return []
	
	# Calculate compatibility matrix
	n_users = len(valid_users)
	compatibility_matrix = np.zeros((n_users, n_users))
	
	for i, user1 in enumerate(valid_users):
		for j, user2 in enumerate(valid_users):
			if i != j:
				compatibility_matrix[i][j] = _calculate_compatibility_score(
					user_features[user1.id], user_features[user2.id]
				)
	
	# Use KMeans clustering with optimal number of clusters
	optimal_k = min(5, max(2, len(valid_users) // 3))
	optimal_k = min(optimal_k, len(valid_users))
	
	if optimal_k >= len(valid_users):
		# If we can't form multiple groups, create one group
		groups = [valid_users]
	else:
		# Prepare features for clustering
		X = np.array([user_features[user.id] for user in valid_users])
		
		# Standardize features
		scaler = StandardScaler()
		X_scaled = scaler.fit_transform(X)
		
		# Apply KMeans clustering
		model = KMeans(n_clusters=optimal_k, n_init=10, random_state=42)
		labels = model.fit_predict(X_scaled)
		
		# Group users by cluster
		groups = []
		for cluster_id in range(optimal_k):
			cluster_users = [valid_users[i] for i in range(len(valid_users)) if labels[i] == cluster_id]
			if len(cluster_users) >= 2:  # Only include groups with at least 2 members
				groups.append(cluster_users)
	
	# Format groups for output
	formatted_groups = []
	for group_users in groups:
		member_prefs = [prefs_map[user.id] for user in group_users if user.id in prefs_map]
		suggested_times = _suggest_times(member_prefs)
		
		formatted_groups.append({
			"course_id": course.course_id,
			"course_name": course.name,
			"members": [{"email": user.email, "name": user.name} for user in group_users],
			"suggested_times": suggested_times,
			"group_size": len(group_users)
		})
	
	return formatted_groups


def run_matching_for_user(db: Session, user: User) -> Dict[str, Any]:
	"""Run AI-powered matching for a specific user."""
	try:
		# Get user's enrolled courses
		rows = db.query(UserCourse).filter(UserCourse.user_id == user.id).all()
		course_ids = [r.course_id for r in rows]
		courses = db.query(Course).filter(Course.id.in_(course_ids)).all() if course_ids else []
		
		all_groups = []
		
		for course in courses:
			# Get all users enrolled in this course
			user_course_rows = db.query(UserCourse).filter(UserCourse.course_id == course.id).all()
			user_ids = [r.user_id for r in user_course_rows]
			users = db.query(User).filter(User.id.in_(user_ids)).all() if user_ids else []
			
			# Get preferences for all users
			prefs_map = {p.user_id: p for p in db.query(Preference).filter(Preference.user_id.in_(user_ids)).all()}
			
			# Form groups for this course
			course_groups = _form_groups_advanced(users, prefs_map, course)
			all_groups.extend(course_groups)
		
		return {"groups": all_groups}
		
	except Exception as e:
		# Log error and return empty result
		print(f"Error in matching: {str(e)}")
		return {"groups": [], "error": str(e)}
