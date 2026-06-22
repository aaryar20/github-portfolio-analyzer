import streamlit as st
import requests
import pandas as pd
import matplotlib.pyplot as plt

# -------------------------
# PAGE CONFIG
# -------------------------

st.set_page_config(
    page_title="GitHub Portfolio Analyzer",
    page_icon="📊",
    layout="wide"
)

st.title("📊 GitHub Portfolio Analyzer")
st.markdown("Analyze any public GitHub profile")

# -------------------------
# USER INPUT
# -------------------------

username = st.text_input("Enter GitHub Username")

if username:

    user_url = f"https://api.github.com/users/{username}"
    response = requests.get(user_url)

    if response.status_code == 200:

        data = response.json()

        # -------------------------
        # PROFILE SECTION
        # -------------------------

        st.header("👤 Profile Information")

        if data.get("avatar_url"):
            st.image(
                data["avatar_url"],
                width=150
            )

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "Followers",
                data.get("followers", 0)
            )

        with col2:
            st.metric(
                "Following",
                data.get("following", 0)
            )

        with col3:
            st.metric(
                "Repositories",
                data.get("public_repos", 0)
            )

        st.write("### Name")
        st.write(data.get("name"))

        st.write("### Bio")
        st.write(data.get("bio"))

        st.write("### Location")
        st.write(data.get("location"))

        st.write("### GitHub Profile")
        st.write(data.get("html_url"))

        st.write("### Account Created")
        st.write(data.get("created_at"))

        # -------------------------
        # REPOSITORIES
        # -------------------------

        repo_url = f"https://api.github.com/users/{username}/repos"
        repos = requests.get(repo_url).json()

        if repos:

            repo_data = []

            total_stars = 0
            total_forks = 0

            languages = {}

            for repo in repos:

                total_stars += repo["stargazers_count"]
                total_forks += repo["forks_count"]

                language = repo["language"]

                if language:
                    languages[language] = (
                        languages.get(language, 0) + 1
                    )

                repo_data.append({
                    "Repository": repo["name"],
                    "Stars": repo["stargazers_count"],
                    "Forks": repo["forks_count"],
                    "Language": language,
                    "Updated": repo["updated_at"][:10]
                })

            repo_df = pd.DataFrame(repo_data)

            # -------------------------
            # PROJECT METRICS
            # -------------------------

            st.header("📈 Repository Metrics")

            col1, col2 = st.columns(2)

            with col1:
                st.metric(
                    "⭐ Total Stars",
                    total_stars
                )

            with col2:
                st.metric(
                    "🍴 Total Forks",
                    total_forks
                )

            # -------------------------
            # PORTFOLIO SCORE
            # -------------------------

            portfolio_score = (
                len(repos) * 5
                + total_stars * 2
                + data.get("followers", 0)
            )

            st.header("🏅 Portfolio Score")

            st.metric(
                "Score",
                portfolio_score
            )

            if portfolio_score < 50:
                st.warning(
                    "Beginner GitHub Profile"
                )

            elif portfolio_score < 150:
                st.info(
                    "Growing GitHub Profile"
                )

            else:
                st.success(
                    "Strong GitHub Profile"
                )

            # -------------------------
            # SEARCH & SORT
            # -------------------------

            st.header("🔍 Repository Explorer")

            search_term = st.text_input(
                "Search Repository"
            )

            sort_option = st.selectbox(
                "Sort By",
                [
                    "Stars",
                    "Forks",
                    "Name"
                ]
            )

            if search_term:

                repo_df = repo_df[
                    repo_df["Repository"]
                    .str.contains(
                        search_term,
                        case=False,
                        na=False
                    )
                ]

            if sort_option == "Stars":

                repo_df = repo_df.sort_values(
                    by="Stars",
                    ascending=False
                )

            elif sort_option == "Forks":

                repo_df = repo_df.sort_values(
                    by="Forks",
                    ascending=False
                )

            elif sort_option == "Name":

                repo_df = repo_df.sort_values(
                    by="Repository"
                )

            # -------------------------
            # TABLE
            # -------------------------

            st.subheader("📋 Repository Details")

            st.dataframe(
                repo_df,
                use_container_width=True,
                hide_index=True
            )

            st.header("📈 Activity Analytics")
            repo_df["Updated"] = pd.to_datetime(
                 repo_df["Updated"]
                 )
            recent_repos = repo_df.sort_values(
                 by="Updated",
                 ascending=False)
            st.write("Most Recently Updated Repository:")
            st.write(recent_repos.iloc[0]["Repository"])

            activity_df = (
                 repo_df.groupby(
                      repo_df["Updated"].dt.year)
                      .size() 
                      .reset_index(name="Repositories"))
            fig, ax = plt.subplots()
            ax.plot(
                 activity_df["Updated"],
                 activity_df["Repositories"],
                 marker="o")
            ax.set_title("Repository Activity by Year")
            ax.set_xlabel("Year")
            ax.set_ylabel("Repositories")
            st.pyplot(fig)

            # -------------------------
            # CSV DOWNLOAD
            # -------------------------

            csv = repo_df.to_csv(
                index=False
            ).encode("utf-8")

            st.download_button(
                label="📥 Download CSV Report",
                data=csv,
                file_name=f"{username}_report.csv",
                mime="text/csv"
            )

            # -------------------------
            # TOP REPOSITORY
            # -------------------------

            top_repo = max(
                repos,
                key=lambda x: x["stargazers_count"]
            )

            st.header("🏆 Top Repository")

            st.write(
                f"**{top_repo['name']}** "
                f"⭐ {top_repo['stargazers_count']} Stars")
            

            # -------------------------
            # LANGUAGE ANALYSIS
            # -------------------------

            st.header("💻 Language Analysis")

            if languages:

                most_used_language = max(
                    languages,
                    key=languages.get
                )

                st.metric(
                    "Most Used Language",
                    most_used_language
                )

                lang_df = pd.DataFrame(
                    list(languages.items()),
                    columns=[
                        "Language",
                        "Count"
                    ]
                )

                st.dataframe(
                    lang_df,
                    use_container_width=True,
                    hide_index=True
                )

                fig, ax = plt.subplots(
                    figsize=(6, 6)
                )

                ax.pie(
                    lang_df["Count"],
                    labels=lang_df["Language"],
                    autopct="%1.1f%%"
                )

                ax.set_title(
                    "Language Usage"
                )

                st.pyplot(fig)
                            # -------------------------
            # SKILL EXTRACTION
            # -------------------------

            st.header("🧠 Skill Extraction")

            skill_map = {
                "Python": "Backend Development",
                "JavaScript": "Frontend Development",
                "TypeScript": "Frontend Development",
                "Java": "Object-Oriented Programming",
                "C++": "Data Structures & Algorithms",
                "C": "Systems Programming",
                "HTML": "Web Development",
                "CSS": "UI Development",
                "Dart": "Flutter Development"
            }

            skills = set()

            for lang in languages:
                if lang in skill_map:
                    skills.add(skill_map[lang])

            st.metric(
                "Detected Skills",
                len(skills)
            )

            for skill in skills:
                st.success(skill)

            # -------------------------
            # AI PORTFOLIO REVIEW
            # -------------------------

            st.header("🤖 AI Portfolio Review")

            feedback = []

            if len(repos) < 5:
                feedback.append(
                    "Create more public repositories to demonstrate consistency."
                )

            if total_stars < 10:
                feedback.append(
                    "Build projects that attract community engagement and stars."
                )

            if data.get("followers", 0) < 20:
                feedback.append(
                    "Increase visibility through open-source contributions."
                )

            if len(languages) < 3:
                feedback.append(
                    "Explore additional technologies to diversify your portfolio."
                )

            if not feedback:

                st.success(
                    "Excellent GitHub profile with strong engagement and technology diversity."
                )

            else:

                for item in feedback:
                    st.warning(item)

        else:
            st.warning("No repositories found.")

    else:
        st.error("GitHub user not found.")
