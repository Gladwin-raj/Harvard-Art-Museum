# Harvard-Art-Museum
**🏛️ Harvard Artifacts Collection**

This project is an interactive data exploration and visualization app built using the Harvard Art Museums Public API. It allows users to fetch artifact data, organize it into a MySQL database, and run SQL queries directly through a Streamlit interface.

***🔍 Features***

- **API Integration:** Fetch artifact metadata, media details, and color information from the Harvard Art Museums API.

- **Database Storage:** Structured storage in MySQL with relational tables (artifact_metadata, artifact_media, artifact_colors).

- **ETL Pipeline:** Extract → Transform → Load pipeline for artifact data.

- **Streamlit UI:** Interactive interface to collect data, insert into SQL, and query results dynamically.

- **Predefined SQL Queries:** Run domain-specific queries like:

    - Unique cultures and classifications

   - Artifacts by period/century

   - Media counts, color usage, and top-ranked artifacts

   - Departmental and cultural insights

***⚙️ Tech Stack***

- **Python** (Requests, Pandas, Streamlit)

- **MySQL** (artifact storage and queries)

- **Streamlit** (frontend UI for interaction)

***🚀 Project Workflow***

- **Collect Data** – Fetch artifacts by classification from Harvard API.

- **View Data** – Inspect metadata, media, and color tables in the app.

- **Upload to SQL** – Insert fetched records into MySQL database.

- **Run Queries** – Choose from ready-made SQL queries or explore custom insights.
