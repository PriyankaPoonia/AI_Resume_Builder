import streamlit as st
import logic_brain  # Ye tumhari brain file hai

# --- PAGE SETUP ---
st.set_page_config(page_title="AI Resume Builder", layout="wide")

# Styling to remove top padding
st.markdown("""
    <style>
        .block-container { padding-top: 2rem; padding-bottom: 2rem; }
        textarea { font-size: 14px; }
    </style>
""", unsafe_allow_html=True)

st.title("🚀 AI-Powered Resume Builder")

# --- SESSION STATE (Memory for dynamic fields) ---
if 'proj_count' not in st.session_state: st.session_state.proj_count = 1
if 'edu_count' not in st.session_state: st.session_state.edu_count = 1
if 'exp_count' not in st.session_state: st.session_state.exp_count = 1


# Functions to add more fields
def add_edu(): st.session_state.edu_count += 1


def add_proj(): st.session_state.proj_count += 1


def add_exp(): st.session_state.exp_count += 1


# --- MAIN LAYOUT (Left: Inputs, Right: Results) ---
col1, col2 = st.columns([1, 1])

# ================= LEFT SIDE: INPUT FORMS =================
with col1:
    st.header("📝 Your Details")

    # 1. Personal Info
    with st.expander("👤 Personal Information", expanded=True):
        name = st.text_input("Full Name", placeholder="e.g. Rahul Sharma")
        c1, c2 = st.columns(2)
        email = c1.text_input("Email")
        phone = c2.text_input("Phone")
        linkedin = c1.text_input("LinkedIn URL")
        github = c2.text_input("GitHub URL")

    # 2. Education
    with st.expander("🎓 Education", expanded=False):
        education_list = []
        for i in range(st.session_state.edu_count):
            st.markdown(f"**Education {i + 1}**")
            c1, c2 = st.columns(2)
            deg = c1.text_input(f"Degree", key=f"deg_{i}", placeholder="B.Tech CS")
            clg = c2.text_input(f"College", key=f"clg_{i}")
            yr = st.text_input(f"Year", key=f"yr_{i}", placeholder="2025")
            education_list.append({"Degree": deg, "College": clg, "Year": yr})
            st.divider()
        st.button("➕ Add Education", on_click=add_edu)

    # 3. Work Experience (With AI Improve Button)
    with st.expander("💼 Work Experience", expanded=True):
        st.info("💡 Tip: JD paste karne ke baad 'AI Improve' button dabana.")
        experience_list = []
        for i in range(st.session_state.exp_count):
            st.markdown(f"**Experience {i + 1}**")
            role = st.text_input(f"Role", key=f"role_{i}", placeholder="Intern / Developer")
            comp = st.text_input(f"Company", key=f"comp_{i}")
            desc = st.text_area(f"Description", key=f"desc_{i}", height=100)

            # --- AI IMPROVE BUTTON (MAGIC FEATURE) ---
            # Hum JD ko access karne ke liye session state ya baad mein define variable use karenge.
            # Filhal ye button tabhi kaam karega jab user ne niche JD daal diya ho.
            if st.button(f"✨ AI Improve This", key=f"ai_exp_{i}"):
                # Note: Streamlit re-run karta hai, isliye JD variable shayad abhi empty ho agar niche likha hai.
                # Isliye hum JD ko sabse upar define kar sakte the, par UI flow mein wo niche acha lagta hai.
                # Hum temporary fix karte hain: User ko bolte hain pehle JD dale.
                st.warning("Ensure JD is pasted below first!")

            experience_list.append({"Role": role, "Company": comp, "Description": desc})
            st.divider()
        st.button("➕ Add Experience", on_click=add_exp)

    # 4. Projects
    with st.expander("🚀 Projects", expanded=False):
        project_list = []
        for i in range(st.session_state.proj_count):
            st.markdown(f"**Project {i + 1}**")
            title = st.text_input(f"Title", key=f"ptitle_{i}")
            tech = st.text_input(f"Tech Stack", key=f"ptech_{i}")
            pdesc = st.text_area(f"Description", key=f"pdesc_{i}")
            project_list.append({"Title": title, "Tech": tech, "Description": pdesc})
            st.divider()
        st.button("➕ Add Project", on_click=add_proj)

    # 5. Skills & JD
    with st.expander("🎯 Skills & Target Job (Important)", expanded=True):
        skills = st.text_area("Skills (Comma separated)", placeholder="Python, ML, Streamlit...")
        st.markdown("---")
        jd = st.text_area("Paste Job Description (JD) Here", height=150, placeholder="Copy-paste the JD here...")

    # MAIN BUTTON
    submitted = st.button("🚀 Generate Resume & Analyze", type="primary")

# ================= RIGHT SIDE: ANALYSIS & OUTPUT =================
with col2:
    st.header("📊 Analysis & Download")

    if not submitted:
        # Empty State
        st.info("👈 Fill details on the left and click Generate.")
        st.markdown("""
            <div style="border: 2px dashed #ccc; padding: 40px; text-align: center; color: #888;">
                Your AI Analysis & Resume Preview will appear here.
            </div>
        """, unsafe_allow_html=True)

    else:
        st.success("Processing...")

        # 1. Prepare Data
        # Strings banate hain analysis ke liye
        edu_text = " ".join([f"{e['Degree']} {e['College']}" for e in education_list])
        proj_text = " ".join([f"{p['Title']} {p['Tech']} {p['Description']}" for p in project_list])
        exp_text = " ".join([f"{x['Role']} {x['Description']}" for x in experience_list])
        full_resume_text = f"{name} {skills} {edu_text} {proj_text} {exp_text}"

        # 2. Call Logic Brain
        match_score, missing_keywords = logic_brain.calculate_match(full_resume_text, jd)

        # 3. Display Score
        c1, c2 = st.columns([1, 2])
        with c1:
            st.metric("JD Match Score", f"{match_score}%")
        with c2:
            st.progress(match_score / 100)
            if match_score < 50:
                st.error("Low Match - Needs Improvement")
            elif match_score < 80:
                st.warning("Good Match - Can be better")
            else:
                st.success("Excellent Match!")

        # 4. Missing Keywords
        if missing_keywords:
            with st.expander("🔍 Missing Keywords (Add these!)", expanded=True):
                st.write(", ".join([f"`{k}`" for k in missing_keywords[:10]]))

        st.divider()

        # 5. Template Selection
        st.subheader("🎨 Resume Design")
        template_choice = st.selectbox("Select Template", ["Classic", "Modern"])
        selected_file = "modern.html" if "Modern" in template_choice else "classic.html"

        # 6. AUTO OPTIMIZE BUTTON (The GenAI Magic)
        st.subheader("🤖 AI Resume Writer")
        if st.button("✨ Auto-Rewrite Resume for this JD"):
            with st.spinner("AI is rewriting your resume to match the JD..."):
                try:
                    # Summary/Experience Rewrite Logic
                    optimized_experiences = []
                    for exp in experience_list:
                        # Call Logic Brain AI function
                        new_desc = logic_brain.ai_optimize_text(exp['Description'], jd, "Experience")
                        optimized_experiences.append({
                            "Role": exp['Role'],
                            "Company": exp['Company'],
                            "Description": new_desc
                        })

                    # Update Data with AI Text
                    final_data = {
                        "Name": name, "Email": email, "Phone": phone,
                        "LinkedIn": linkedin, "GitHub": github,
                        "Education": education_list,
                        "Projects": project_list,
                        "Experience": optimized_experiences,  # <-- Updated
                        "Skills": skills
                    }
                    st.success("✅ Resume Rewritten with AI Keywords!")

                except Exception as e:
                    st.error(f"AI Error: {e} (Check API Key in logic_brain.py)")
                    final_data = None
        else:
            # Agar AI button nahi dabaya toh normal data use karo
            final_data = {
                "Name": name, "Email": email, "Phone": phone,
                "LinkedIn": linkedin, "GitHub": github,
                "Education": education_list,
                "Projects": project_list,
                "Experience": experience_list,
                "Skills": skills
            }

        # 7. DOWNLOAD BUTTON
        if final_data:
            resume_html = logic_brain.generate_resume_html(final_data, selected_file)
            st.download_button(
                label=f"⬇️ Download {template_choice} Resume",
                data=resume_html,
                file_name=f"{name}_Resume.html",
                mime="text/html"
            )