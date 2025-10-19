from flask import Flask, jsonify, request
import psycopg2
import os
import json
import requests
from dotenv import load_dotenv


load_dotenv()  

app = Flask(__name__) #creates a new Flask web application instance

def get_db_connection():  #function to establish a connection to the PostgreSQL database
    conn = psycopg2.connect(    
        dbname="legislators_db",    
        user="asish",
        host="localhost",
        port=5432
    )
    return conn

@app.route('/') #defines a route for the root URL of the application
def index(): #function that handles requests to the root URL
    return jsonify({"message": "Welcome to the US Legislators API!"}) #returns a JSON response with a welcome message


@app.route('/api/legislators', methods=['GET']) #defines a route for the /api/legislators URL that accepts GET requests
def get_legislators(): #function that handles requests to fetch legislators
    state = request.args.get('state') #retrieves query parameters from the request URL
    party = request.args.get('party')
    type_ = request.args.get('type')
    url = request.args.get('url')
    
    conn = get_db_connection() #establishes a connection to the database
    cur = conn.cursor() #creates a cursor object to execute SQL queries
    
    query = "SELECT govtrack_id, first_name, last_name, type, state, party, url FROM legislators WHERE 1=1" 
    params = []

    if state: #if the state parameter is provided, add a condition to the SQL query
        query += " AND state = %s" #adds a condition to filter by state
        params.append(state) #appends the state value to the params list
    if party:
        query += " AND party = %s"
        params.append(party)
    if type_:
        query += " AND type = %s"
        params.append(type_)
    if url:
        query += " AND url = %s"
        params.append(url)

    cur.execute(query, params)
    rows = cur.fetchall()
    print(rows)
    cur.close()
    conn.close()

    legislators = [
        {
            "govtrack_id": r[0],
            "first_name": r[1],
            "last_name": r[2],
            "type": r[3],
            "state": r[4],
            "party": r[5],
            "url": r[6]
        } for r in rows
    ]
    return jsonify(legislators)


@app.route('/api/legislators/<int:govtrack_id>', methods=['GET'])
def get_legislator_by_id(govtrack_id):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT govtrack_id, first_name, last_name, birthday, gender, type, state, district, party, url
        FROM legislators
        WHERE govtrack_id = %s
    """, (govtrack_id,))
    row = cur.fetchone()
    cur.close()
    conn.close()

    if row is None:
        return jsonify({"error": "Legislator not found"}), 404

    legislator = {
        "govtrack_id": row[0],
        "first_name": row[1],
        "last_name": row[2],
        "birthday": str(row[3]),
        "gender": row[4],
        "type": row[5],
        "state": row[6],
        "district": row[7],
        "party": row[8],
        "url": row[9]
    }
    return jsonify(legislator)

@app.route('/api/stats/party', methods=['GET'])
def get_party_stats():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT party, COUNT(*) 
        FROM legislators
        GROUP BY party
    """)
    rows = cur.fetchall()
    cur.close()
    conn.close()

    stats = {row[0]: row[1] for row in rows}
    return jsonify(stats)


# Load state data once at startup
STATES_FILE = os.path.join(os.path.dirname(__file__), 'states', 'states.json')
with open(STATES_FILE, 'r') as f:
    STATES = json.load(f)

@app.route('/api/legislators/<int:govtrack_id>/weather', methods=['GET'])
def get_legislator_weather(govtrack_id):
    WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")
    if not WEATHER_API_KEY:
        return jsonify({"error": "Weather API key not configured"}), 500

    conn = get_db_connection() #creates a connection to your database - PostgreSQL, allows Python to talk to the database
    cur = conn.cursor() # cursor is like a "pointer" or "handle" to perform SQL commands.
    cur.execute("SELECT first_name, last_name, state FROM legislators WHERE govtrack_id = %s", (govtrack_id,)) #executes a SQL query to fetch the legislator’s details
    row = cur.fetchone() #retrieves a single row from the results of your query
    cur.close() #This closes the curso
    conn.close() #This closes the database connection

    if row is None:
        return jsonify({"error": "Legislator not found"}), 404

    first_name, last_name, state = row #unpacks the fetched row into individual variables
    capital = STATES.get(state) #looks up the capital city for the legislator’s state using the STATES dictionary
    if not capital: #if the capital city is not found in the STATES dictionary
        return jsonify({"error": "State capital not found"}), 500 #returns an error response

    # Fetch weather from OpenWeatherMap
    weather_url = f"http://api.openweathermap.org/data/2.5/weather?q={capital}&appid={WEATHER_API_KEY}&units=imperial" #constructs the URL to fetch weather data for the capital city using the OpenWeatherMap API
    response = requests.get(weather_url) #sends an HTTP GET request to the constructed URL to retrieve the weather data
    if response.status_code != 200: #checks if the response status code indicates an error
        return jsonify({"error": "Unable to fetch weather data"}), 502 #returns an error response if the weather data cannot be fetched

    weather_data = response.json() #parses the JSON response from the weather API into a Python dictionary

    result = { 
        "govtrack_id": govtrack_id,
        "first_name": first_name,
        "last_name": last_name,
        "state": state,
        "capital": capital,
        "weather": {
            "description": weather_data["weather"][0]["description"],
            "temperature": weather_data["main"]["temp"],
            "humidity": weather_data["main"]["humidity"]
        }
    } #constructs the final result dictionary containing legislator details and weather information

    return jsonify(result) #returns the result as a JSON response

if __name__ == '__main__': #driver function
    app.run(debug=True) #starts the Flask development server with debugging enabled