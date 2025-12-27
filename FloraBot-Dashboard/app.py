import os
import json
import datetime
import numpy as np
from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_cors import CORS

# Import the realistic tomato model instead of using the embedded class
from realistic_tomato_model import RealisticTomatoModel, RealisticTomatoDSS

app = Flask(__name__, static_folder='static', template_folder='templates')
CORS(app)  # Enable CORS for all routes

# Initialize the DSS with realistic model
dss = RealisticTomatoDSS()

# Store user sessions (in a real app, use a database)
sessions = {}

@app.route('/')
def index():
    """Render the main application page"""
    return render_template('index.html')

@app.route('/api/init', methods=['POST'])
def initialize_session():
    """Initialize a new growing season session"""
    data = request.json
    session_id = data.get('session_id', str(datetime.datetime.now().timestamp()))
    
    try:
        # Parse planting date
        planting_date = datetime.datetime.strptime(
            data.get('planting_date', datetime.datetime.now().strftime('%Y-%m-%d')),
            '%Y-%m-%d'
        ).date()
        
        # Initialize the DSS for this session
        new_dss = RealisticTomatoDSS()
        new_dss.set_planting_date(planting_date)
        
        # Store session
        sessions[session_id] = {
            'dss': new_dss,
            'planting_date': planting_date,
            'last_updated': datetime.datetime.now(),
            'history': []
        }
        
        # Get current state
        state = new_dss.dssat_model.run(0)
        
        # Add initial state to season log
        new_dss.season_log['dates'].append(planting_date.strftime('%Y-%m-%d'))
        new_dss.season_log['fertilizer_applied'].append(0)
        new_dss.season_log['irrigation_applied'].append(0)
        new_dss.season_log['fruit_weight'].append(state['fruit_weight'])
        new_dss.season_log['biomass'].append(state['biomass'])
        new_dss.season_log['soil_n'].append(state['soil_n'])
        new_dss.season_log['soil_water'].append(state['soil_water'])
        new_dss.season_log['water_stress'].append(state['water_stress'])
        
        return jsonify({
            'success': True,
            'session_id': session_id,
            'planting_date': planting_date.strftime('%Y-%m-%d'),
            'current_state': {
                'growth_stage': state['growth_stage'],
                'fruit_weight': state['fruit_weight'],
                'biomass': state['biomass'],
                'soil_n': state['soil_n'],
                'soil_water': state['soil_water'],
                'water_stress': state['water_stress'],
                'days_since_planting': state['days_since_planting'],
                'current_date': new_dss.current_date.strftime('%Y-%m-%d')
            },
            'chart_data': new_dss.season_log  # Include initial chart data
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400

@app.route('/api/default-data', methods=['GET'])
def get_default_data():
    """Get default data for initial chart loading"""
    try:
        # Create a temporary DSS for default data
        temp_dss = RealisticTomatoDSS()
        planting_date = datetime.date.today() - datetime.timedelta(days=30)  # Start 30 days ago
        temp_dss.set_planting_date(planting_date)
        
        # Generate some default data by simulating 30 days
        # Apply some initial fertilizer and irrigation to kickstart growth
        temp_dss.dssat_model.run(1, 2.0, 10.0)  # Day 1: Apply fertilizer and water
        temp_dss.simulate_days(29, True)  # Simulate 29 more days with recommendations
        
        # Get default session ID
        default_session_id = f"demo_{datetime.datetime.now().timestamp()}"
        
        # Store this session for potential future use
        sessions[default_session_id] = {
            'dss': temp_dss,
            'planting_date': planting_date,
            'last_updated': datetime.datetime.now(),
            'history': [],
            'is_demo': True
        }
        
        # Get current state
        state = temp_dss.dssat_model.run(0)
        
        return jsonify({
            'success': True,
            'session_id': default_session_id,
            'planting_date': planting_date.strftime('%Y-%m-%d'),
            'current_state': {
                'growth_stage': state['growth_stage'],
                'fruit_weight': state['fruit_weight'],
                'biomass': state['biomass'],
                'soil_n': state['soil_n'],
                'soil_water': state['soil_water'],
                'water_stress': state['water_stress'],
                'days_since_planting': state['days_since_planting'],
                'current_date': temp_dss.current_date.strftime('%Y-%m-%d')
            },
            'chart_data': temp_dss.season_log  # Include chart data
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/recommendation', methods=['GET'])
def get_recommendation():
    """Get management recommendations for the current crop state"""
    session_id = request.args.get('session_id')
    
    if not session_id or session_id not in sessions:
        return jsonify({
            'success': False,
            'error': 'Invalid session ID. Please initialize a new session.'
        }), 400
        
    try:
        session = sessions[session_id]
        session_dss = session['dss']
        
        # Get recommendation
        recommendation = session_dss.get_recommendation()
        
        # Update last access time
        session['last_updated'] = datetime.datetime.now()
        
        return jsonify({
            'success': True,
            'recommendation': recommendation,
            'chart_data': session_dss.season_log  # Include chart data
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/update-crop', methods=['POST'])
def update_crop_state():
    """Update crop state with manually entered data"""
    data = request.json
    session_id = data.get('session_id')
    
    if not session_id or session_id not in sessions:
        return jsonify({
            'success': False,
            'error': 'Invalid session ID. Please initialize a new session.'
        }), 400
        
    try:
        session = sessions[session_id]
        session_dss = session['dss']
        
        # Get manual crop data
        growth_stage = data.get('growth_stage')
        fruit_weight = data.get('fruit_weight')
        biomass = data.get('biomass')
        soil_n = data.get('soil_n')
        soil_water = data.get('soil_water')
        water_stress = data.get('water_stress')
        days_since_planting = data.get('days_since_planting')
        
        # Update the crop model
        session_dss.dssat_model.growth_stage = float(growth_stage)
        session_dss.dssat_model.fruit_weight = float(fruit_weight)
        session_dss.dssat_model.biomass = float(biomass)
        session_dss.dssat_model.soil_n = float(soil_n)
        session_dss.dssat_model.soil_water = float(soil_water)
        session_dss.dssat_model.water_stress = float(water_stress)
        session_dss.dssat_model.days_since_planting = int(days_since_planting)
        
        # Get current state
        state = session_dss.dssat_model.run(0)
        
        # Update season log with manual entry
        session_dss.season_log['dates'].append(session_dss.current_date.strftime('%Y-%m-%d'))
        session_dss.season_log['fertilizer_applied'].append(0)  # No fertilizer with manual update
        session_dss.season_log['irrigation_applied'].append(0)  # No irrigation with manual update
        session_dss.season_log['fruit_weight'].append(float(fruit_weight))
        session_dss.season_log['biomass'].append(float(biomass))
        session_dss.season_log['soil_n'].append(float(soil_n))
        session_dss.season_log['soil_water'].append(float(soil_water))
        session_dss.season_log['water_stress'].append(float(water_stress))
        
        # Add to history
        session['history'].append({
            'date': session_dss.current_date.strftime('%Y-%m-%d'),
            'action': {
                'type': 'manual_update',
                'manual_entry': True
            },
            'state': {
                'growth_stage': growth_stage,
                'fruit_weight': fruit_weight,
                'biomass': biomass,
                'soil_n': soil_n,
                'soil_water': soil_water,
                'water_stress': water_stress
            }
        })
        
        # Update last access time
        session['last_updated'] = datetime.datetime.now()
        
        return jsonify({
            'success': True,
            'current_state': {
                'growth_stage': state['growth_stage'],
                'fruit_weight': state['fruit_weight'],
                'biomass': state['biomass'],
                'soil_n': state['soil_n'],
                'soil_water': state['soil_water'],
                'water_stress': state['water_stress'],
                'days_since_planting': state['days_since_planting'],
                'current_date': session_dss.current_date.strftime('%Y-%m-%d')
            },
            'chart_data': session_dss.season_log  # Include chart data
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/advance', methods=['POST'])
def advance_simulation():
    """Advance the simulation by a specified number of days"""
    data = request.json
    session_id = data.get('session_id')
    
    if not session_id or session_id not in sessions:
        return jsonify({
            'success': False,
            'error': 'Invalid session ID. Please initialize a new session.'
        }), 400
        
    try:
        session = sessions[session_id]
        session_dss = session['dss']
        
        # Get parameters
        days = int(data.get('days', 7))
        apply_recommendation = data.get('apply_recommendation', True)
        
        # Advance simulation
        result = session_dss.simulate_days(days, apply_recommendation)
        
        # Add to history
        session['history'].append({
            'date': session_dss.current_date.strftime('%Y-%m-%d'),
            'action': {
                'days': days,
                'apply_recommendation': apply_recommendation,
                'fertilizer_applied': result.get('fertilizer_applied', 0),
                'irrigation_applied': result.get('irrigation_applied', 0)
            },
            'state': {
                'growth_stage': result.get('growth_stage', 0),
                'fruit_weight': result.get('fruit_weight', 0),
                'biomass': result.get('biomass', 0),
                'soil_n': result.get('soil_n', 0),
                'soil_water': result.get('soil_water', 0),
                'water_stress': result.get('water_stress', 0)
            }
        })
        
        # Update last access time
        session['last_updated'] = datetime.datetime.now()
        
        return jsonify({
            'success': True,
            'result': result,
            'chart_data': session_dss.season_log  # Include chart data
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/simulate-season', methods=['POST'])
def simulate_season():
    """Run a full season simulation"""
    data = request.json
    session_id = data.get('session_id')
    
    if not session_id or session_id not in sessions:
        return jsonify({
            'success': False,
            'error': 'Invalid session ID. Please initialize a new session.'
        }), 400
        
    try:
        session = sessions[session_id]
        session_dss = session['dss']
        
        # Get parameters
        interval = int(data.get('interval', 7))
        apply_recommendations = data.get('apply_recommendations', True)
        
        # Run full season simulation
        results = session_dss.run_until_harvest(
            interval=interval,
            apply_recommendations=apply_recommendations,
            reset_to_start=True
        )
        
        # Generate chart data from season log
        chart_data = session_dss.season_log
        
        # Update session with results
        session['simulation_results'] = results
        session['chart_data'] = chart_data
        session['last_updated'] = datetime.datetime.now()
        
        return jsonify({
            'success': True,
            'results': results,
            'chart_data': chart_data
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/history', methods=['GET'])
def get_history():
    """Get the management history for a session"""
    session_id = request.args.get('session_id')
    
    if not session_id or session_id not in sessions:
        return jsonify({
            'success': False,
            'error': 'Invalid session ID. Please initialize a new session.'
        }), 400
        
    try:
        session = sessions[session_id]
        return jsonify({
            'success': True,
            'history': session.get('history', []),
            'chart_data': session['dss'].season_log
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/cleanup', methods=['GET'])
def cleanup_sessions():
    """Clean up old sessions (for maintenance)"""
    # Clean up sessions older than 1 hour
    cutoff = datetime.datetime.now() - datetime.timedelta(hours=1)
    old_sessions = [sid for sid, s in sessions.items() if s['last_updated'] < cutoff]
    
    for sid in old_sessions:
        del sessions[sid]
    
    return jsonify({
        'success': True,
        'deleted_sessions': len(old_sessions),
        'active_sessions': len(sessions)
    })

@app.route('/static/<path:path>')
def serve_static(path):
    """Serve static files"""
    return send_from_directory('static', path)

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('DEBUG', 'True').lower() == 'true'
    app.run(host='0.0.0.0', port=port, debug=debug)