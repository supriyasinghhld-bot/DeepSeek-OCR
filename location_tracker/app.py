from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from datetime import datetime
import json
import os

app = Flask(__name__)
CORS(app)

# Configuration
PHONE_NUMBER = "+919155921433"
DATA_FILE = "location_data.json"

# Initialize data file if it doesn't exist
if not os.path.exists(DATA_FILE):
    with open(DATA_FILE, 'w') as f:
        json.dump({"locations": []}, f)

def load_locations():
    """Load location data from JSON file"""
    try:
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    except:
        return {"locations": []}

def save_locations(data):
    """Save location data to JSON file"""
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f, indent=2)

@app.route('/')
def index():
    """Render the main tracking page"""
    return render_template('index.html', phone_number=PHONE_NUMBER)

@app.route('/track')
def track():
    """Render the mobile tracker page"""
    return render_template('track.html', phone_number=PHONE_NUMBER)

@app.route('/api/location', methods=['GET'])
def get_location():
    """Get the latest location"""
    data = load_locations()
    locations = data.get('locations', [])
    
    if locations:
        return jsonify({
            'success': True,
            'location': locations[-1],
            'phone_number': PHONE_NUMBER
        })
    else:
        return jsonify({
            'success': False,
            'message': 'No location data available'
        }), 404

@app.route('/api/locations', methods=['GET'])
def get_all_locations():
    """Get all location history"""
    data = load_locations()
    return jsonify({
        'success': True,
        'locations': data.get('locations', []),
        'phone_number': PHONE_NUMBER,
        'count': len(data.get('locations', []))
    })

@app.route('/api/location', methods=['POST'])
def add_location():
    """Add a new location"""
    try:
        location_data = request.get_json()
        
        # Validate required fields
        if not all(key in location_data for key in ['latitude', 'longitude']):
            return jsonify({
                'success': False,
                'message': 'Missing required fields: latitude, longitude'
            }), 400
        
        # Load existing data
        data = load_locations()
        
        # Create new location entry
        new_location = {
            'latitude': float(location_data['latitude']),
            'longitude': float(location_data['longitude']),
            'accuracy': location_data.get('accuracy', 'Unknown'),
            'timestamp': datetime.now().isoformat(),
            'address': location_data.get('address', 'Unknown'),
            'speed': location_data.get('speed', 0),
            'battery': location_data.get('battery', 'Unknown')
        }
        
        # Add to locations list
        data['locations'].append(new_location)
        
        # Keep only last 100 locations
        if len(data['locations']) > 100:
            data['locations'] = data['locations'][-100:]
        
        # Save to file
        save_locations(data)
        
        return jsonify({
            'success': True,
            'message': 'Location added successfully',
            'location': new_location
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error adding location: {str(e)}'
        }), 500

@app.route('/api/location/clear', methods=['DELETE'])
def clear_locations():
    """Clear all location history"""
    save_locations({"locations": []})
    return jsonify({
        'success': True,
        'message': 'All locations cleared'
    })

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get tracking statistics"""
    data = load_locations()
    locations = data.get('locations', [])
    
    if not locations:
        return jsonify({
            'success': True,
            'stats': {
                'total_locations': 0,
                'first_tracked': None,
                'last_tracked': None
            }
        })
    
    return jsonify({
        'success': True,
        'stats': {
            'total_locations': len(locations),
            'first_tracked': locations[0]['timestamp'],
            'last_tracked': locations[-1]['timestamp'],
            'phone_number': PHONE_NUMBER
        }
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
