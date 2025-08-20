import requests
import mysql.connector
import pandas as pd
import streamlit as st

#======= API AND URL KEYS =======
API_KEY = "86818a13-d0fe-4c7c-aaa6-661d5bd510ae"


#======= DATABASE COMNNECTION =======
mydb = mysql.connector.connect(
 host="localhost",
 user="root",
 password="",
 database = "HARVARD_ART_MUSEUM"
)
mycursor = mydb.cursor(buffered=True)

#======= SQL TABLE CREATION =======
def create_tables():
  mycursor.execute("""
              CREATE TABLE IF NOT EXISTS artifact_metadata (
                id INTEGER PRIMARY KEY,
                title TEXT,
                culture TEXT,
                period TEXT,
                century TEXT,
                medium TEXT,
                dimmension TEXT,
                description TEXT,
                department TEXT,
                classification TEXT,
                accessionyear INTEGER,
                accessionmethod TEXT)""")
  
  mycursor.execute("""
              CREATE TABLE IF NOT EXISTS artifact_media (
                object_id INTEGER,
                image_count INT,
                media_count INT,
                color_count INT,
                rank INT,
                datebegin INT,
                dateend INT,
                FOREIGN KEY(object_id) REFERENCES artifact_metadata(id))""")
  mycursor.execute("""
              CREATE TABLE IF NOT EXISTS artifact_colors (
                object_id INT,
                color TEXT,
                spectrum TEXT,
                hue TEXT,
                percent REAL,
                css3 TEXT,
                FOREIGN KEY(object_id) REFERENCES artifact_metadata(id))""")
create_tables()
  
  # ========== DATA COLLECTION PER CLASS ==========
def classes(API_KEY,class_name):
    all_records = []
    API_URL = "https://api.harvardartmuseums.org/object"
    for page in range(1,26):
        params = {
          "apikey": API_KEY,
          "size": 100,
          "page": page,
          "hasimage": 1,
          "classification": class_name 
        }
        
        response = requests.get(API_URL, params=params)
        
        data = response.json()
        records = data.get('records',[])
        all_records.extend(records)
        
        return all_records
      
# ======= Collecting metadata, media and color details =======
      
def artifact_details(records):
    
      artifact_metadata = []
      artifact_media = []
      artifact_colors = []

      for i in records:
          artifact_metadata.append(dict(id = i['id'],
              title = i['title'],
              culture = i['culture'],
              period = i['period'],
              century = i['century'],
              medium = i['medium'],
              dimensions = i['dimensions'],
              description = i['description'],
              department = i['department'],
              classification = i['classification'],
              accessionyear = i['accessionyear'],
              accessionmethod = i['accessionmethod']
              ))
    
          artifact_media.append(dict(object_id = i['objectid'],
              image_count = i['imagecount'],
              media_count = i['mediacount'],
              color_count = i['colorcount'],
              rank= i['rank'],
              datebegin = i['datebegin'],
              dateend = i['dateend']
              ))
    
          color_details = i.get('colors')
      if color_details:
        for j in color_details:
          artifact_colors.append(dict(object_id = i['objectid'],
              color = j['color'],                        
              spectrum = j['spectrum'],
              hue = j['hue'],
              percent = j['percent'],
              css3 = j['css3']
              ))
      
      
      return artifact_metadata,artifact_media,artifact_colors
      
# ========== DATA INSERTION ==========      
      
def insert_values(metadata,media,color):
    insert_meta = """INSERT INTO artifact_metadata values(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"""
    insert_media = """INSERT INTO artifact_media values(%s, %s, %s, %s, %s, %s, %s)"""
    insert_color = """INSERT INTO artifact_colors values(%s, %s, %s, %s, %s, %s)"""
    
    for i in metadata:
      values1 = (i['id'], i['title'], i['culture'], i['period'], i['century'], i['medium'], i['dimensions'], i['description'], i['department'], i['classification'], i['accessionyear'], i['accessionmethod'])
      mycursor.execute(insert_meta,values1)
      
    for i in media:
      values2 = (i['object_id'], i['image_count'], i['media_count'], i['color_count'], i['rank'], i['datebegin'], i['dateend'])
      mycursor.execute(insert_media,values2)
    
    for i in color:
      values3 = (i['object_id'], i['color'], i['spectrum'], i['hue'], i['percent'], i['css3'])
      mycursor.execute(insert_color,values3)
      
    mydb.commit()  
    
# ======================= STREAMLIT UI ========================

st.set_page_config(page_title="Harvard Art Museum", layout="wide")

st.title("🏛️Harvard’s Artifacts Collection🪶📜")

# ================= SIDEBAR =================
st.sidebar.header("🔎 Navigation")
menu = st.sidebar.radio("Go to:", ["Home", "Collect Data", "Upload to SQL Database", "SQL Queries"])

# ================= HOME =================
if menu == "Home":
    st.info("Welcome to the Harvard Artifacts Explorer App. Use the sidebar to navigate.")

# ================= COLLECT DATA =================
elif menu == "Collect Data":
    st.subheader("📥 Collect Data from API")
    classification = st.selectbox("Select Classification",["Accessories (non-art)","Photographs","Drawings","Prints","Paintings","Sculpture","Coins","Vessels","Textile Arts","Archival Material","Fragments","Manuscripts","Seals","Straus Materials"])

    if st.button("Fetch Data"):
        if classification.strip() != "":
            records = classes(API_KEY, classification)
            metadata, media, color = artifact_details(records)

            tab1, tab2, tab3 = st.tabs(["🗂 Metadata", "🖼 Media", "🎨 Colors"])
            with tab1:
                st.dataframe(pd.DataFrame(metadata))
            with tab2:
                st.dataframe(pd.DataFrame(media))
            with tab3:
                st.dataframe(pd.DataFrame(color))
        else:
            st.error("❌ Please enter a classification.")

# ================= UPLOAD TO DB =================
elif menu == "Upload to SQL Database":
    st.subheader("💾 Upload Collected Data into Database")

    mycursor.execute("SELECT DISTINCT classification FROM artifact_metadata")
    result = mycursor.fetchall()
    classes_list = [i[0] for i in result]

    classification = st.selectbox("Select Classification",["Accessories (non-art)","Photographs","Drawings","Prints","Paintings","Sculpture","Coins","Vessels","Textile Arts","Archival Material","Fragments","Manuscripts","Seals","Straus Materials"])
    if st.button("Insert into DB"):
        if classification not in classes_list:
            records = classes(API_KEY, classification)
            metadata, media, color = artifact_details(records)
            insert_values(metadata, media, color)
            st.success("✅ Data inserted successfully")

            tab1, tab2, tab3 = st.tabs(["🗂 Metadata", "🖼 Media", "🎨 Colors"])
            with tab1:
                mycursor.execute("SELECT * FROM artifact_metadata")
                df1 = pd.DataFrame(mycursor.fetchall(), columns=[i[0] for i in mycursor.description])
                st.dataframe(df1)

            with tab2:
                mycursor.execute("SELECT * FROM artifact_media")
                df2 = pd.DataFrame(mycursor.fetchall(), columns=[i[0] for i in mycursor.description])
                st.dataframe(df2)

            with tab3:
                mycursor.execute("SELECT * FROM artifact_colors")
                df3 = pd.DataFrame(mycursor.fetchall(), columns=[i[0] for i in mycursor.description])
                st.dataframe(df3)
        else:
            st.warning("⚠️ Classification already exists in database.")
            
# ================= SQL QUERIES =================
elif menu == "SQL Queries":
  st.title("📊 SQL Queries")
     # ✅ Connect to DB
  mydb = mysql.connector.connect(
   host="localhost",
   user="root",
   password="",
   database = "HARVARD_ART_MUSEUM"
   )
  mycursor = mydb.cursor(buffered=True)
 # Category selection
  category = st.radio("Choose a table / query type:", [
        "🏺 artifact_metadata",
        "🖼️ artifact_media",
        "🎨 artifact_colors",
        "🔗 Join-Based Queries",
        "📌 Addtional Qureies"
    ])

  query_choice = None
  query = None
  params = None

    # ================= artifact_metadata =================
  if category == "🏺 artifact_metadata":
        query_choice = st.selectbox("Pick a query:", [
            "List all artifacts from the 11th century belonging to Byzantine culture.",
            "What are the unique cultures represented in the artifacts?",
            "List all artifacts from the Archaic Period.",
            "List artifact titles ordered by accession year in descending order.",
            "How many artifacts are there per department?"
        ])

        if query_choice == "List all artifacts from the 11th century belonging to Byzantine culture.":
            query = """SELECT * FROM artifact_metadata 
                       WHERE century LIKE '%11th century%' 
                       AND culture = 'Byzantine'"""

        elif query_choice == "What are the unique cultures represented in the artifacts?":
            query = "SELECT DISTINCT culture FROM artifact_metadata"

        elif query_choice == "List all artifacts from the Archaic Period.":
            query = """SELECT * 
                      FROM artifact_metadata 
                      WHERE period = 'Archaic'"""
                      
        elif query_choice == "List artifact titles ordered by accession year in descending order.":
            query = """SELECT title, accessionyear FROM artifact_metadata ORDER BY accessionyear DESC"""

        elif query_choice == "How many artifacts are there per department?":
            query = "SELECT department, COUNT(*) as artifact_count FROM artifact_metadata GROUP BY department"

    # ================= artifact_media =================
  elif category == "🖼️ artifact_media":
        query_choice = st.selectbox("Pick a query:", [
            "Which artifacts have more than 1 image?",
            "What is the average rank of all artifacts?",
            "Which artifacts have a higher colorcount than mediacount?",
            "List all artifacts created between 1500 and 1600.",
            "How many artifacts have no media files?"
        ])

        if query_choice == "Which artifacts have more than 1 image?":
            query = """SELECT object_id, image_count 
                       FROM artifact_media            
                       WHERE image_count > 1;"""

        elif query_choice == "What is the average rank of all artifacts?":
            query = "SELECT AVG(rank) as avg_rank FROM artifact_media"

        elif query_choice == "Which artifacts have a higher colorcount than mediacount?":
            query = """ SELECT object_id, color_count, media_count 
                        FROM artifact_media 
                        WHERE color_count > media_count;"""

        elif query_choice == "List all artifacts created between 1500 and 1600.":
            query = """SELECT object_id, datebegin, dateend
                      FROM artifact_media
                      WHERE datebegin >= 1500 AND dateend <= 1600;"""

        elif query_choice == "How many artifacts have no media files?":
            query = """SELECT COUNT(*) as no_media_count 
                       FROM artifact_media 
                       WHERE media_count = 0 OR media_count IS NULL;"""

    # ================= artifact_colors =================
  elif category == "🎨 artifact_colors":
        query_choice = st.selectbox("Pick a query:", [
            "What are all the distinct hues used in the dataset?",
            "What are the top 5 most used colors by frequency?",
            "What is the average coverage percentage for each hue?",
            "List all colors used for a given object ID.",
            "What is the total number of color entries in the dataset?"
        ])

        if query_choice == "What are all the distinct hues used in the dataset?":
            query = "SELECT DISTINCT hue FROM artifact_colors"

        elif query_choice == "What are the top 5 most used colors by frequency?":
            query = """SELECT hue, COUNT(*) as freq 
                       FROM artifact_colors 
                       GROUP BY hue ORDER BY freq DESC LIMIT 5"""

        elif query_choice == "What is the average coverage percentage for each hue?":
            query = "SELECT hue, AVG(percent) as avg_coverage FROM artifact_colors GROUP BY hue"

        elif query_choice == "List all colors used for a given object ID.":
            object_id = st.text_input("Enter Object ID:")
            if object_id:
                query = "SELECT * FROM artifact_colors WHERE objectid = %s"
                params = (object_id,)

        elif query_choice == "What is the total number of color entries in the dataset?":
            query = "SELECT COUNT(*) as total_colors FROM artifact_colors"

    # ================= Join-Based Queries =================
  elif category == "🔗 Join-Based Queries":
        query_choice = st.selectbox("Pick a query:", [
            "List artifact titles and hues for all artifacts belonging to the Byzantine culture.",
            "List each artifact title with its associated hues.",
            "Get artifact titles, cultures, and media ranks where the period is not null.",
            "Find artifact titles ranked in the top 10 that include the color hue 'Grey'.",
            "How many artifacts exist per classification, and what is the average media count for each?"
        ])

        if query_choice == "List artifact titles and hues for all artifacts belonging to the Byzantine culture.":
            query = """SELECT m.title, c.hue 
                       FROM artifact_metadata m 
                       JOIN artifact_colors c ON m.id = c.object_id 
                       WHERE m.culture = 'Byzantine'"""

        elif query_choice == "List each artifact title with its associated hues.":
            query = """SELECT m.title, c.hue 
                       FROM artifact_metadata m 
                       JOIN artifact_colors c ON m.id = c.object_id"""

        elif query_choice == "Get artifact titles, cultures, and media ranks where the period is not null.":
            query = """SELECT m.title, m.culture, media.rank 
                       FROM artifact_metadata m 
                       JOIN artifact_media media ON m.id = media.object_id 
                       WHERE m.period IS NOT NULL"""

        elif query_choice == "Find artifact titles ranked in the top 10 that include the color hue 'Grey'.":
            query = """SELECT m.title, media.rank, c.hue 
                       FROM artifact_metadata m 
                       JOIN artifact_media media ON m.id = media.object_id 
                       JOIN artifact_colors c ON m.id = c.object_id 
                       WHERE media.rank <= 10 AND c.hue = 'Grey'"""

        elif query_choice == "How many artifacts exist per classification, and what is the average media count for each?":
            query = """SELECT m.classification , COUNT(*) as artifact_count, 
                       AVG(media_count) as avg_media                     
                       FROM artifact_metadata m 
                       JOIN artifact_media a ON m.id = a.object_id
                       GROUP BY m.classification"""
  
  #==================== Additional Queries ===================
  elif category == "📌 Addtional Qureies":
        query_choice = st.selectbox("Pick a query:",[
            "List the top 10 most recent artifacts based on accession year.",
            "Find all artifacts where the culture is NULL or missing.",
            "Get the average accession year of artifacts per culture.",
            "Which departments have the highest number of Byzantine artifacts?",
            "Which departments have the highest average artifact accession year?"
        ])
  
        if query_choice == "List the top 10 most recent artifacts based on accession year.":
          query = """SELECT title, accessionyear 
                     FROM artifact_metadata 
                     ORDER BY accessionyear DESC LIMIT 10"""

        elif query_choice == "Find all artifacts where the culture is NULL or missing.":
            query = """SELECT * FROM artifact_metadata 
                       WHERE culture IS NULL OR culture = ''"""

        elif query_choice == "Get the average accession year of artifacts per culture.":
            query = """SELECT culture, AVG(accessionyear) as avg_year 
                       FROM artifact_metadata 
                       WHERE accessionyear IS NOT NULL 
                       GROUP BY culture"""

        elif query_choice == "Which departments have the highest number of Byzantine artifacts?":
            query = """SELECT department, COUNT(*) as total 
                       FROM artifact_metadata 
                       WHERE culture = 'Byzantine' 
                       GROUP BY department 
                       ORDER BY total DESC"""

        elif query_choice == "Which departments have the highest average artifact accession year?":
            query = """SELECT department, AVG(accessionyear) as avg_accession_year
                       FROM artifact_metadata
                       WHERE accessionyear IS NOT NULL
                       GROUP BY department
                       ORDER BY avg_accession_year DESC"""
  
         
    # ================= Run Query =================
  if query:
        mycursor.execute(query, params) if params else mycursor.execute(query)
        result = mycursor.fetchall()

        if result:
            df = pd.DataFrame(result, columns=[desc[0] for desc in mycursor.description])
            st.dataframe(df, use_container_width=True)
        else:
            st.warning("⚠️ No results found for this query.")
