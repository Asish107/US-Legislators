Setting up the PostgreSQL database and schema.

--Install and start PostgreSQL using the below commands

brew install postgresql
brew services start postgresql

--Log into PostgreSQL

psql postgres

--CREATE a DATABASE 

CREATE DATABASE legislators_db;

Create a table schema 

psql -U your_username -d legislators_db -f create_table.sql

By doing this we will create the legislators table in legislators_db database.


Executing the Data Ingestion Script

Here we load all current U.S. legislator records from the legislators-current.csv into legislators_db database.

The ingestion script (ingest.py) reads data from data/legislators-current.csv and inserts it into the legislators table in PostgreSQL.

Before running the ingestion script:
Make sure that PostgreSQL is running.
Verify the legislators_db database and legislators table exist.
Also confirm that data/ folder contains legislators-current.csv

Run the script using python ingest.py and it will 
Connect to legislators_db database.
Reads each record from the CSV file.
Checks and converts the data types.
Inserts each legislator into the database.
Skips any records that already exist based on govtrack_id.

Now, the legislators_db table will contain all legislator records from the CSV.


Installing all required project dependencies

pip install flask psycopg2-binary python-dotenv requests


Flask app uses the OpenWeatherMap API to fetch real-time weather data.
To keep the API key secure, we stored it in .env file instead of hardcoding it in the source code.
Created a file named .env in the root.

Our Flask app loads the environment variable using python-dotenv.



Launching the Flask Web Server - 

We can use - flask run or just run python app.py to start the Flask app.
The API is now live at - 
 * Running on http://127.0.0.1:5000

Once the server is running, we can try a few routes:
1. GET /api/legislators
Fetch all legislators:
127.0.0.1:5000/api/legislators
![alt text](image-4.png)

2. GET /api/legislators/<id>
Filter legislators by govtrack_id
http://127.0.0.1:5000/api/legislators/457036
![alt text](image-5.png)

Not Found if the govtrack_id is not present:
![alt text](image-6.png)

Filter legislators by state and type:
127.0.0.1:5000/api/legislators?state=TX&type=rep
![alt text](image-2.png)

3. GET /api/stats/party
Filter legislators by state or party:
127.0.0.1:5000/api/legislators?state=NY&party=Democrat
![alt text](image-7.png)

4.  Get weather for a legislator:
Example:
http://127.0.0.1:5000/api/legislators/412223/weather
![alt text](image-1.png)

