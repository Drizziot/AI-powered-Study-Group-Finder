import json
import requests
import streamlit as st
from datetime import datetime, timedelta
import pandas as pd

# Set page config FIRST - must be the first Streamlit command
st.set_page_config(page_title="Study Group Finder", page_icon="📚", layout="wide")

try:
	API_BASE = st.secrets["api"]["API_BASE"]
except:
	API_BASE = "http://127.0.0.1:8000"

def api(path: str):
	return f"{API_BASE}{path}"

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 2rem 0;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .success-box {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        border-radius: 5px;
        padding: 1rem;
        margin: 1rem 0;
    }
    .error-box {
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        border-radius: 5px;
        padding: 1rem;
        margin: 1rem 0;
    }
    .info-box {
        background-color: #d1ecf1;
        border: 1px solid #bee5eb;
        border-radius: 5px;
        padding: 1rem;
        margin: 1rem 0;
    }
    .group-card {
        border: 1px solid #dee2e6;
        border-radius: 8px;
        padding: 1rem;
        margin: 0.5rem 0;
        background-color: #f8f9fa;
    }
    .availability-grid {
        display: grid;
        grid-template-columns: repeat(24, 1fr);
        gap: 1px;
        margin: 1rem 0;
    }
    .time-slot {
        width: 20px;
        height: 20px;
        border: 1px solid #ccc;
        background-color: #e9ecef;
    }
    .time-slot.available {
        background-color: #28a745;
    }
</style>
""", unsafe_allow_html=True)

if "auth" not in st.session_state:
	st.session_state.auth = None

# Main header
st.markdown('<div class="main-header"><h1>📚 AI-Powered Study Group Finder</h1><p>Connect with fellow students and form study groups based on your courses and preferences</p></div>', unsafe_allow_html=True)

# Authentication section
with st.sidebar:
	st.header("🔐 Account")
	
	if st.session_state.auth:
		st.success(f"Logged in as: {st.session_state.auth.get('user_email', 'Unknown')}")
		if st.button("Logout", type="secondary"):
			st.session_state.auth = None
			st.rerun()
	else:
		email = st.text_input("📧 Email", placeholder="your.email@university.edu")
		password = st.text_input("🔒 Password", type="password", placeholder="Enter your password")
		
		col1, col2 = st.columns(2)
		with col1:
			if st.button("Sign Up", type="primary"):
				if email and password:
					resp = requests.post(api("/api/users/"), json={"email": email, "password": password, "name": email.split("@")[0]})
					if resp.ok:
						st.success("✅ Account created! You can log in now.")
					else:
						st.error(f"❌ {resp.text}")
				else:
					st.error("Please fill in both email and password")
		
		with col2:
			if st.button("Log In", type="secondary"):
				if email and password:
					resp = requests.post(api("/api/auth/login"), data={"username": email, "password": password})
					if resp.ok:
						st.session_state.auth = resp.json()
						st.rerun()
					else:
						st.error("❌ Invalid credentials")
				else:
					st.error("Please fill in both email and password")

if not st.session_state.auth:
	st.markdown('<div class="info-box"><h3>👋 Welcome!</h3><p>Please log in or create an account to start finding study groups.</p></div>', unsafe_allow_html=True)
	st.stop()

# Main content tabs
tab1, tab2, tab3, tab4 = st.tabs(["👤 Profile", "📚 Courses", "⏰ Availability", "🔍 Find Groups"])

with tab1:
	st.header("👤 Profile & Preferences")
	
	auth_headers = {"Authorization": f"Bearer {st.session_state.auth['access_token']}"}
	
	# Load existing profile data
	profile_resp = requests.get(api("/api/preferences/"), headers=auth_headers)
	if profile_resp.ok:
		profile_data = profile_resp.json()
		st.success("✅ Profile loaded successfully!")
	else:
		profile_data = {
			"name": "",
			"major": "",
			"year": "Freshman",
			"learning_style": "visual",
			"availability": None
		}
	
	col1, col2 = st.columns(2)
	with col1:
		name = st.text_input("👤 Full Name", value=profile_data.get("name", ""), placeholder="Enter your full name")
		major = st.text_input("🎓 Major", value=profile_data.get("major", ""), placeholder="e.g., Computer Science")
	
	with col2:
		year_options = ["Freshman", "Sophomore", "Junior", "Senior", "Graduate"]
		year_index = year_options.index(profile_data.get("year", "Freshman"))
		year = st.selectbox("📅 Academic Year", year_options, index=year_index)
		
		learning_style_options = ["visual", "auditory", "reading", "kinesthetic"]
		learning_style_index = learning_style_options.index(profile_data.get("learning_style", "visual"))
		learning_style = st.selectbox("🧠 Learning Style", 
			learning_style_options, 
			index=learning_style_index,
			help="Visual: Learn through images and diagrams\nAuditory: Learn through listening\nReading: Learn through text\nKinesthetic: Learn through hands-on activities")
	
	if st.button("💾 Save Profile", type="primary"):
		resp = requests.post(api("/api/preferences/"), headers=auth_headers, json={
			"name": name,
			"major": major,
			"year": year,
			"learning_style": learning_style,
		})
		if resp.ok:
			st.success("✅ Profile saved successfully!")
			st.rerun()
		else:
			st.error(f"❌ Error: {resp.text}")

with tab2:
	st.header("📚 Course Management")
	
	auth_headers = {"Authorization": f"Bearer {st.session_state.auth['access_token']}"}
	
	# Smart Course Enrollment - Try to enroll first, create if doesn't exist
	st.subheader("📚 Smart Course Enrollment")
	st.markdown("Enter a course ID to enroll. If the course doesn't exist, we'll help you create it!")
	
	col1, col2 = st.columns([2, 1])
	with col1:
		course_id = st.text_input("Course ID", placeholder="e.g., CS101, MATH201", key="smart_course_id")
	with col2:
		if st.button("📚 Enroll/Create Course", type="primary", use_container_width=True):
			if course_id:
				# First, try to enroll in existing course
				enroll_resp = requests.post(api("/api/courses/enroll"), headers=auth_headers, json={"course_id": course_id})
				
				if enroll_resp.ok:
					# Successfully enrolled in existing course
					st.success("✅ Successfully enrolled in existing course!")
					st.rerun()
				elif enroll_resp.status_code == 404:
					# Course doesn't exist, offer to create it
					st.warning(f"⚠️ Course '{course_id}' doesn't exist yet.")
					
					# Show course creation form
					with st.expander("➕ Create New Course", expanded=True):
						st.markdown(f"**Course ID:** `{course_id}`")
						course_name = st.text_input("Course Name", placeholder="e.g., Introduction to Computer Science", key="create_course_name")
						
						if st.button("➕ Create and Enroll", type="primary"):
							if course_name:
								# Create the course
								create_resp = requests.post(api("/api/courses/"), headers=auth_headers, json={"course_id": course_id, "name": course_name})
								if create_resp.ok:
									# Now enroll in the newly created course
									enroll_resp2 = requests.post(api("/api/courses/enroll"), headers=auth_headers, json={"course_id": course_id})
									if enroll_resp2.ok:
										st.success("✅ Course created and enrolled successfully!")
										st.rerun()
									else:
										st.error(f"❌ Course created but enrollment failed: {enroll_resp2.text}")
								else:
									st.error(f"❌ Error creating course: {create_resp.text}")
							else:
								st.error("Please enter a course name")
				else:
					# Other error (already enrolled, etc.)
					if "already_enrolled" in enroll_resp.text:
						st.info("ℹ️ You're already enrolled in this course!")
					else:
						st.error(f"❌ Error: {enroll_resp.text}")
			else:
				st.error("Please enter a Course ID")
	
	# Display enrolled courses
	st.subheader("📋 My Enrolled Courses")
	courses_resp = requests.get(api("/api/courses/mine"), headers=auth_headers)
	if courses_resp.ok:
		courses = courses_resp.json()
		if courses:
			for course in courses:
				st.markdown(f"• **{course['course_id']}**: {course['name']}")
		else:
			st.info("No courses enrolled yet. Use the enrollment form above to add courses.")
	else:
		st.error(f"❌ Error loading courses: {courses_resp.text}")
	
	# Show all available courses
	st.subheader("🌐 All Available Courses")
	all_courses_resp = requests.get(api("/api/courses/"), headers=auth_headers)
	if all_courses_resp.ok:
		all_courses = all_courses_resp.json()
		if all_courses:
			st.markdown("These are all the courses that have been created in the system:")
			for course in all_courses:
				st.markdown(f"• **{course['course_id']}**: {course['name']}")
		else:
			st.info("No courses have been created yet. Be the first to add a course!")
	else:
		st.error(f"❌ Error loading all courses: {all_courses_resp.text}")

with tab3:
	st.header("⏰ Set Your Availability")
	st.markdown("Configure when you're available for study group meetings. Green indicates available times.")
	
	auth_headers = {"Authorization": f"Bearer {st.session_state.auth['access_token']}"}
	
	# Create a more user-friendly availability interface
	st.subheader("📅 Weekly Availability")
	
	days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
	hours = list(range(24))
	
	# Load existing availability data
	profile_resp = requests.get(api("/api/preferences/"), headers=auth_headers)
	if profile_resp.ok:
		profile_data = profile_resp.json()
		saved_availability = profile_data.get("availability")
		if saved_availability:
			st.session_state.availability_matrix = saved_availability
			st.success("✅ Availability loaded successfully!")
		else:
			st.session_state.availability_matrix = [[0 for _ in range(24)] for _ in range(7)]
	else:
		st.session_state.availability_matrix = [[0 for _ in range(24)] for _ in range(7)]
	
	# Initialize availability matrix if not exists
	if "availability_matrix" not in st.session_state:
		st.session_state.availability_matrix = [[0 for _ in range(24)] for _ in range(7)]
	
	# Create a simpler availability interface
	st.markdown("**Select your available time slots:**")
	
	# Create time slots in a more manageable way
	time_slots = []
	for hour in range(24):
		time_slots.append(f"{hour:02d}:00-{hour+1:02d}:00" if hour < 23 else "23:00-24:00")
	
	# Group time slots into rows of 6 for better display
	time_rows = [time_slots[i:i+6] for i in range(0, len(time_slots), 6)]
	
	for day_idx, day in enumerate(days):
		st.markdown(f"### {day}")
		
		# Create columns for each time slot row
		for row_idx, time_row in enumerate(time_rows):
			cols = st.columns(len(time_row))
			for col_idx, time_slot in enumerate(time_row):
				hour = row_idx * 6 + col_idx
				if hour < 24:  # Make sure we don't exceed 24 hours
					with cols[col_idx]:
						available = st.checkbox(
							time_slot,
							value=bool(st.session_state.availability_matrix[day_idx][hour]),
							key=f"avail_{day_idx}_{hour}"
						)
						st.session_state.availability_matrix[day_idx][hour] = 1 if available else 0
	
	if st.button("💾 Save Availability", type="primary"):
		resp = requests.post(api("/api/preferences/"), headers=auth_headers, json={
			"availability": st.session_state.availability_matrix,
		})
		if resp.ok:
			st.success("✅ Availability saved successfully!")
		else:
			st.error(f"❌ Error: {resp.text}")

with tab4:
	st.header("🔍 Find Study Groups")
	st.markdown("Discover study groups based on your enrolled courses and preferences.")
	
	auth_headers = {"Authorization": f"Bearer {st.session_state.auth['access_token']}"}
	
	if st.button("🔍 Find Study Groups", type="primary", use_container_width=True):
		with st.spinner("🤖 AI is analyzing your preferences and finding the best study groups..."):
			resp = requests.post(api("/api/matching/run"), headers=auth_headers)
			
		if resp.ok:
			matches = resp.json()
			groups = matches.get("groups", [])
			
			if groups:
				st.success(f"🎉 Found {len(groups)} study group(s) for you!")
				
				for i, group in enumerate(groups, 1):
					with st.expander(f"📚 Group {i}: {group['course_id']} ({len(group['members'])} members)", expanded=True):
						st.markdown("### 👥 Members")
						for member in group["members"]:
							st.markdown(f"• **{member.get('name', 'Unknown')}** ({member['email']})")
						
						st.markdown("### ⏰ Suggested Meeting Times")
						suggested_times = group.get("suggested_times", [])
						if suggested_times:
							time_df = pd.DataFrame(suggested_times)
							time_df['day'] = time_df['day'].map({0: 'Monday', 1: 'Tuesday', 2: 'Wednesday', 3: 'Thursday', 4: 'Friday', 5: 'Saturday', 6: 'Sunday'})
							time_df['hour'] = time_df['hour'].apply(lambda x: f"{x:02d}:00")
							time_df['score'] = time_df['score'].apply(lambda x: f"{x} members available")
							time_df = time_df.rename(columns={'day': 'Day', 'hour': 'Time', 'score': 'Availability'})
							st.dataframe(time_df, use_container_width=True)
						else:
							st.info("No specific meeting times suggested. Consider updating your availability preferences.")
			else:
				st.info("🤷 No study groups found. Try enrolling in more courses or check back later when more students join!")
		else:
			st.error(f"❌ Error finding study groups: {resp.text}")

# Footer
st.markdown("---")
st.markdown("### 📖 How it works")
st.markdown("""
1. **Complete your profile** with your academic information and learning style
2. **Enroll in courses** you're taking this semester
3. **Set your availability** for study group meetings
4. **Find study groups** using our AI-powered matching system that considers your preferences, availability, and course enrollment
""")
