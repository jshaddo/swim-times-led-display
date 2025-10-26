#!/usr/bin/env python3
"""
Web-based Time Entry Interface
Provides a simple web UI for manually entering swim times
Run: python3 web_entry.py
Access: http://localhost:5000 or http://<pi-ip>:5000
"""

from flask import Flask, render_template_string, request, jsonify
import json
from datetime import datetime
import os

app = Flask(__name__)

# Get the directory where this script is located
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(SCRIPT_DIR)
DATA_FILE = os.path.join(PROJECT_DIR, "data", "swim_times.json")

# Motivational Time Standards for 13-year-old boys (SCY)
STANDARDS_SCY = {
    '50 Free': {'BB': 25.99, 'A': 24.79, 'AA': 23.49, 'AAA': 22.49, 'AAAA': 21.79},
    '100 Free': {'BB': 56.49, 'A': 53.79, 'AA': 50.99, 'AAA': 48.79, 'AAAA': 47.29},
    '200 Free': {'BB': 123.49, 'A': 117.49, 'AA': 111.29, 'AAA': 106.49, 'AAAA': 103.29},
    '500 Free': {'BB': 332.99, 'A': 316.99, 'AA': 300.49, 'AAA': 287.99, 'AAAA': 279.29},
    '1000 Free': {'BB': 698.99, 'A': 665.99, 'AA': 631.99, 'AAA': 605.99, 'AAAA': 587.99},
    '1650 Free': {'BB': 1169.99, 'A': 1114.99, 'AA': 1058.99, 'AAA': 1014.99, 'AAAA': 984.99},
    '50 Back': {'BB': 29.59, 'A': 28.19, 'AA': 26.69, 'AAA': 25.59, 'AAAA': 24.79},
    '100 Back': {'BB': 63.49, 'A': 60.49, 'AA': 57.29, 'AAA': 54.89, 'AAAA': 53.19},
    '200 Back': {'BB': 137.99, 'A': 131.49, 'AA': 124.49, 'AAA': 119.29, 'AAAA': 115.49},
    '50 Breast': {'BB': 32.79, 'A': 31.19, 'AA': 29.59, 'AAA': 28.39, 'AAAA': 27.49},
    '100 Breast': {'BB': 71.49, 'A': 68.09, 'AA': 64.49, 'AAA': 61.79, 'AAAA': 59.89},
    '200 Breast': {'BB': 155.99, 'A': 148.49, 'AA': 140.49, 'AAA': 134.69, 'AAAA': 130.49},
    '50 Fly': {'BB': 28.79, 'A': 27.39, 'AA': 25.99, 'AAA': 24.89, 'AAAA': 24.09},
    '100 Fly': {'BB': 63.99, 'A': 60.99, 'AA': 57.79, 'AAA': 55.29, 'AAAA': 53.59},
    '200 Fly': {'BB': 141.99, 'A': 135.29, 'AA': 128.29, 'AAA': 122.99, 'AAAA': 119.19},
    '100 IM': {'BB': 65.99, 'A': 62.89, 'AA': 59.59, 'AAA': 57.09, 'AAAA': 55.29},
    '200 IM': {'BB': 142.99, 'A': 136.29, 'AA': 129.29, 'AAA': 123.99, 'AAAA': 120.19},
    '400 IM': {'BB': 308.99, 'A': 294.49, 'AA': 279.49, 'AAA': 267.99, 'AAAA': 259.49}
}

# Motivational Time Standards for 13-year-old boys (LCM)
STANDARDS_LCM = {
    '50 Free': {'BB': 29.19, 'A': 27.79, 'AA': 26.29, 'AAA': 25.19, 'AAAA': 24.39},
    '100 Free': {'BB': 63.49, 'A': 60.39, 'AA': 57.19, 'AAA': 54.69, 'AAAA': 52.99},
    '200 Free': {'BB': 138.99, 'A': 132.19, 'AA': 125.19, 'AAA': 119.89, 'AAAA': 116.19},
    '400 Free': {'BB': 299.99, 'A': 285.49, 'AA': 270.49, 'AAA': 259.09, 'AAAA': 251.09},
    '800 Free': {'BB': 619.99, 'A': 589.99, 'AA': 558.99, 'AAA': 535.49, 'AAAA': 519.49},
    '1500 Free': {'BB': 1179.99, 'A': 1122.99, 'AA': 1063.99, 'AAA': 1019.99, 'AAAA': 989.99},
    '50 Back': {'BB': 33.29, 'A': 31.69, 'AA': 29.99, 'AAA': 28.79, 'AAAA': 27.89},
    '100 Back': {'BB': 71.49, 'A': 68.09, 'AA': 64.49, 'AAA': 61.79, 'AAAA': 59.89},
    '200 Back': {'BB': 155.99, 'A': 148.49, 'AA': 140.49, 'AAA': 134.69, 'AAAA': 130.49},
    '50 Breast': {'BB': 36.89, 'A': 35.09, 'AA': 33.29, 'AAA': 31.89, 'AAAA': 30.89},
    '100 Breast': {'BB': 80.49, 'A': 76.59, 'AA': 72.49, 'AAA': 69.49, 'AAAA': 67.29},
    '200 Breast': {'BB': 175.99, 'A': 167.49, 'AA': 158.49, 'AAA': 151.89, 'AAAA': 147.09},
    '50 Fly': {'BB': 32.39, 'A': 30.79, 'AA': 29.19, 'AAA': 27.99, 'AAAA': 27.09},
    '100 Fly': {'BB': 72.09, 'A': 68.59, 'AA': 64.99, 'AAA': 62.19, 'AAAA': 60.29},
    '200 Fly': {'BB': 160.99, 'A': 153.19, 'AA': 145.19, 'AAA': 139.09, 'AAAA': 134.79},
    '200 IM': {'BB': 161.99, 'A': 154.19, 'AA': 146.19, 'AAA': 140.09, 'AAAA': 135.79},
    '400 IM': {'BB': 349.99, 'A': 333.09, 'AA': 315.49, 'AAA': 302.39, 'AAAA': 293.09}
}

# Motivational Time Standards for 13-year-old boys (SCM)
STANDARDS_SCM = {
    '50 Free': {'BB': 28.39, 'A': 27.09, 'AA': 25.59, 'AAA': 24.59, 'AAAA': 23.79},
    '100 Free': {'BB': 61.49, 'A': 58.59, 'AA': 55.49, 'AAA': 53.09, 'AAAA': 51.49},
    '200 Free': {'BB': 134.99, 'A': 128.49, 'AA': 121.69, 'AAA': 116.59, 'AAAA': 112.99},
    '400 Free': {'BB': 291.99, 'A': 277.99, 'AA': 263.29, 'AAA': 252.29, 'AAAA': 244.59},
    '800 Free': {'BB': 603.99, 'A': 574.99, 'AA': 544.99, 'AAA': 522.09, 'AAAA': 506.49},
    '1500 Free': {'BB': 1149.99, 'A': 1094.99, 'AA': 1037.99, 'AAA': 994.99, 'AAAA': 965.49},
    '50 Back': {'BB': 32.39, 'A': 30.79, 'AA': 29.19, 'AAA': 27.99, 'AAAA': 27.09},
    '100 Back': {'BB': 69.49, 'A': 66.19, 'AA': 62.69, 'AAA': 60.09, 'AAAA': 58.19},
    '200 Back': {'BB': 151.99, 'A': 144.79, 'AA': 137.09, 'AAA': 131.39, 'AAAA': 127.29},
    '50 Breast': {'BB': 35.89, 'A': 34.19, 'AA': 32.39, 'AAA': 31.09, 'AAAA': 30.09},
    '100 Breast': {'BB': 78.49, 'A': 74.69, 'AA': 70.69, 'AAA': 67.79, 'AAAA': 65.69},
    '200 Breast': {'BB': 171.99, 'A': 163.69, 'AA': 154.89, 'AAA': 148.39, 'AAAA': 143.69},
    '50 Fly': {'BB': 31.49, 'A': 29.99, 'AA': 28.39, 'AAA': 27.29, 'AAAA': 26.39},
    '100 Fly': {'BB': 70.09, 'A': 66.79, 'AA': 63.29, 'AAA': 60.59, 'AAAA': 58.79},
    '200 Fly': {'BB': 156.99, 'A': 149.49, 'AA': 141.69, 'AAA': 135.79, 'AAAA': 131.59},
    '100 IM': {'BB': 71.99, 'A': 68.59, 'AA': 64.99, 'AAA': 62.29, 'AAAA': 60.39},
    '200 IM': {'BB': 157.99, 'A': 150.49, 'AA': 142.59, 'AAA': 136.69, 'AAAA': 132.49},
    '400 IM': {'BB': 341.99, 'A': 325.49, 'AA': 308.29, 'AAA': 295.49, 'AAAA': 286.49}
}

def get_standards_for_course(course):
    """Get the appropriate standards based on course"""
    if course == 'LCM':
        return STANDARDS_LCM
    elif course == 'SCM':
        return STANDARDS_SCM
    else:  # Default to SCY
        return STANDARDS_SCY

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Swim Times Entry</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        .container {
            max-width: 800px;
            margin: 0 auto;
            background: white;
            border-radius: 10px;
            padding: 30px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        }
        h1 {
            color: #667eea;
            margin-bottom: 10px;
            text-align: center;
        }
        .subtitle {
            text-align: center;
            color: #666;
            margin-bottom: 30px;
        }
        .form-group {
            margin-bottom: 20px;
        }
        label {
            display: block;
            margin-bottom: 5px;
            font-weight: 600;
            color: #333;
        }
        input, select {
            width: 100%;
            padding: 10px;
            border: 2px solid #e0e0e0;
            border-radius: 5px;
            font-size: 16px;
            transition: border-color 0.3s;
        }
        input:focus, select:focus {
            outline: none;
            border-color: #667eea;
        }
        .time-input-group {
            display: grid;
            grid-template-columns: 1fr 1fr 1fr;
            gap: 10px;
        }
        button {
            background: #667eea;
            color: white;
            border: none;
            padding: 12px 30px;
            border-radius: 5px;
            font-size: 16px;
            font-weight: 600;
            cursor: pointer;
            transition: background 0.3s;
            width: 100%;
            margin-top: 10px;
        }
        button:hover {
            background: #5568d3;
        }
        .times-list {
            margin-top: 30px;
        }
        .time-card {
            background: #f8f9fa;
            padding: 15px;
            border-radius: 5px;
            margin-bottom: 10px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .time-card-info {
            flex-grow: 1;
        }
        .time-card-event {
            font-weight: 600;
            color: #667eea;
            font-size: 18px;
        }
        .time-card-time {
            font-size: 24px;
            font-weight: bold;
            color: #2ecc71;
            margin: 5px 0;
        }
        .time-card-meta {
            color: #666;
            font-size: 14px;
        }
        .delete-btn {
            background: #e74c3c;
            padding: 8px 15px;
            width: auto;
            margin: 0;
        }
        .delete-btn:hover {
            background: #c0392b;
        }
        .message {
            padding: 15px;
            border-radius: 5px;
            margin-bottom: 20px;
            text-align: center;
        }
        .success {
            background: #d4edda;
            color: #155724;
            border: 1px solid #c3e6cb;
        }
        .error {
            background: #f8d7da;
            color: #721c24;
            border: 1px solid #f5c6cb;
        }
        .standard-info {
            background: #fff3cd;
            padding: 10px;
            border-radius: 5px;
            margin-top: 5px;
            font-size: 14px;
            color: #856404;
        }
        .course-badge {
            display: inline-block;
            background: #667eea;
            color: white;
            padding: 2px 8px;
            border-radius: 3px;
            font-size: 12px;
            margin-left: 8px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🏊‍♂️ Swim Times Entry</h1>
        <p class="subtitle">Cooper Shaddock - 13 Years Old - Arkansas LSC</p>
        
        <div id="message"></div>
        
        <form id="timeForm">
            <div class="form-group">
                <label for="course">Course</label>
                <select id="course" name="course" required>
                    <option value="">Select Course</option>
                    <option value="SCY" selected>SCY (Short Course Yards)</option>
                    <option value="SCM">SCM (Short Course Meters)</option>
                    <option value="LCM">LCM (Long Course Meters)</option>
                </select>
            </div>
            
            <div class="form-group">
                <label for="event">Event</label>
                <select id="event" name="event" required>
                    <option value="">Select Event</option>
                    <option value="50 Free">50 Free</option>
                    <option value="100 Free">100 Free</option>
                    <option value="200 Free">200 Free</option>
                    <option value="400 Free">400 Free</option>
                    <option value="500 Free">500 Free</option>
                    <option value="800 Free">800 Free</option>
                    <option value="1000 Free">1000 Free</option>
                    <option value="1500 Free">1500 Free</option>
                    <option value="1650 Free">1650 Free</option>
                    <option value="50 Back">50 Back</option>
                    <option value="100 Back">100 Back</option>
                    <option value="200 Back">200 Back</option>
                    <option value="50 Breast">50 Breast</option>
                    <option value="100 Breast">100 Breast</option>
                    <option value="200 Breast">200 Breast</option>
                    <option value="50 Fly">50 Fly</option>
                    <option value="100 Fly">100 Fly</option>
                    <option value="200 Fly">200 Fly</option>
                    <option value="100 IM">100 IM</option>
                    <option value="200 IM">200 IM</option>
                    <option value="400 IM">400 IM</option>
                </select>
            </div>
            
            <div class="form-group">
                <label>Time</label>
                <div class="time-input-group">
                    <input type="number" id="minutes" placeholder="Min" min="0" value="0">
                    <input type="number" id="seconds" placeholder="Sec" min="0" max="59" step="0.01" required>
                    <input type="text" id="timeDisplay" placeholder="MM:SS.xx" readonly style="background: #f0f0f0;">
                </div>
            </div>
            
            <div class="form-group">
                <label for="date">Date</label>
                <input type="date" id="date" name="date" required>
            </div>
            
            <div class="form-group">
                <label for="meet">Meet Name (optional)</label>
                <input type="text" id="meet" name="meet" placeholder="e.g., Fall Championship">
            </div>
            
            <button type="submit">Add/Update Time</button>
        </form>
        
        <div class="times-list">
            <h2 style="color: #667eea; margin-bottom: 15px;">Current Best Times</h2>
            <div id="timesList"></div>
        </div>
    </div>
    
    <script>
        const minutesInput = document.getElementById('minutes');
        const secondsInput = document.getElementById('seconds');
        const timeDisplay = document.getElementById('timeDisplay');
        const dateInput = document.getElementById('date');
        
        dateInput.valueAsDate = new Date();
        
        function updateTimeDisplay() {
            const min = parseInt(minutesInput.value) || 0;
            const sec = parseFloat(secondsInput.value) || 0;
            if (min > 0) {
                timeDisplay.value = `${min}:${sec.toFixed(2).padStart(5, '0')}`;
            } else {
                timeDisplay.value = sec.toFixed(2);
            }
        }
        
        minutesInput.addEventListener('input', updateTimeDisplay);
        secondsInput.addEventListener('input', updateTimeDisplay);
        
        function timeToSeconds() {
            const min = parseInt(minutesInput.value) || 0;
            const sec = parseFloat(secondsInput.value) || 0;
            return min * 60 + sec;
        }
        
        function showMessage(text, type) {
            const messageDiv = document.getElementById('message');
            messageDiv.className = `message ${type}`;
            messageDiv.textContent = text;
            setTimeout(() => {
                messageDiv.className = '';
                messageDiv.textContent = '';
            }, 3000);
        }
        
        async function loadTimes() {
            try {
                const response = await fetch('/api/times');
                const data = await response.json();
                displayTimes(data.times || []);
            } catch (error) {
                console.error('Error loading times:', error);
            }
        }
        
        function displayTimes(times) {
            const listDiv = document.getElementById('timesList');
            if (times.length === 0) {
                listDiv.innerHTML = '<p style="text-align: center; color: #999;">No times recorded yet</p>';
                return;
            }
            
            listDiv.innerHTML = times.map(time => {
                const timeStr = formatTime(time.time);
                const course = time.course || 'SCY';
                const standardInfo = time.next_standard ? 
                    `<div class="standard-info">Next: ${time.next_standard.level} (${formatTime(time.next_standard.time)}) - Drop ${time.next_standard.improvement_needed.toFixed(2)}s</div>` : 
                    '<div class="standard-info" style="background: #d4edda; color: #155724;">🏆 Top Standard!</div>';
                
                return `
                    <div class="time-card">
                        <div class="time-card-info">
                            <div class="time-card-event">
                                ${time.event}
                                <span class="course-badge">${course}</span>
                            </div>
                            <div class="time-card-time">${timeStr}</div>
                            <div class="time-card-meta">${time.date}${time.meet ? ' - ' + time.meet : ''}</div>
                            ${standardInfo}
                        </div>
                        <button class="delete-btn" onclick="deleteTime('${time.event}', '${course}')">Delete</button>
                    </div>
                `;
            }).join('');
        }
        
        function formatTime(seconds) {
            const min = Math.floor(seconds / 60);
            const sec = (seconds % 60).toFixed(2);
            return min > 0 ? `${min}:${sec.padStart(5, '0')}` : sec;
        }
        
        document.getElementById('timeForm').addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const data = {
                event: document.getElementById('event').value,
                course: document.getElementById('course').value,
                time: timeToSeconds(),
                date: document.getElementById('date').value,
                meet: document.getElementById('meet').value
            };
            
            try {
                const response = await fetch('/api/times', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify(data)
                });
                
                const result = await response.json();
                if (response.ok) {
                    showMessage('Time saved successfully!', 'success');
                    loadTimes();
                    document.getElementById('timeForm').reset();
                    dateInput.valueAsDate = new Date();
                    document.getElementById('course').value = 'SCY';
                    updateTimeDisplay();
                } else {
                    showMessage(result.error || 'Error saving time', 'error');
                }
            } catch (error) {
                showMessage('Error saving time', 'error');
                console.error('Error:', error);
            }
        });
        
        async function deleteTime(event, course) {
            if (!confirm(`Delete best time for ${event} (${course})?`)) return;
            
            try {
                const response = await fetch(`/api/times/${encodeURIComponent(event)}/${encodeURIComponent(course)}`, {
                    method: 'DELETE'
                });
                
                const result = await response.json();
                if (response.ok) {
                    showMessage('Time deleted successfully', 'success');
                    loadTimes();
                } else {
                    showMessage(result.error || 'Error deleting time', 'error');
                }
            } catch (error) {
                showMessage('Error deleting time', 'error');
                console.error('Error:', error);
            }
        }
        
        loadTimes();
    </script>
</body>
</html>
"""

def load_data():
    """Load swim times from JSON file"""
    try:
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {
            'swimmer_name': 'Cooper Shaddock',
            'age': 13,
            'lsc': 'Arkansas LSC',
            'last_updated': datetime.now().isoformat(),
            'times': []
        }
    except Exception as e:
        print(f"Error loading data: {e}")
        return None

def save_data(data):
    """Save swim times to JSON file"""
    try:
        data['last_updated'] = datetime.now().isoformat()
        os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
        with open(DATA_FILE, 'w') as f:
            json.dump(data, f, indent=2)
        return True
    except Exception as e:
        print(f"Error saving data: {e}")
        return False

def get_next_standard(event, current_time, course='SCY'):
    """Find the next motivational time standard"""
    standards_dict = get_standards_for_course(course)
    
    if event not in standards_dict:
        return None
    
    standards = standards_dict[event]
    for level in ['BB', 'A', 'AA', 'AAA', 'AAAA']:
        if current_time > standards[level]:
            return {
                'level': level,
                'time': standards[level],
                'improvement_needed': round(current_time - standards[level], 2)
            }
    return None

@app.route('/')
def index():
    """Main page"""
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/times', methods=['GET'])
def get_times():
    """Get all times"""
    data = load_data()
    if data is None:
        return jsonify({'error': 'Failed to load data'}), 500
    return jsonify(data)

@app.route('/api/times', methods=['POST'])
@app.route('/api/times', methods=['POST'])
def add_time():
    """Add or update a time"""
    try:
        new_time = request.json
        event = new_time['event']
        course = new_time.get('course', 'SCY')
        time_seconds = float(new_time['time'])
        
        if time_seconds <= 0:
            return jsonify({'error': 'Invalid time'}), 400
        
        data = load_data()
        if data is None:
            return jsonify({'error': 'Failed to load data'}), 500
        
        # Find if this event/course combo already exists
        existing_idx = None
        for idx, t in enumerate(data['times']):
            if t['event'] == event and t.get('course', 'SCY') == course:
                existing_idx = idx
                break
        
        # Create time entry
        time_entry = {
            'event': event,
            'course': course,
            'time': time_seconds,
            'date': new_time['date'],
            'meet': new_time.get('meet', '')
        }
        
        # Add next standard info
        next_std = get_next_standard(event, time_seconds, course)
        if next_std:
            time_entry['next_standard'] = next_std
        
        # Update or add
        if existing_idx is not None:
            if time_seconds < data['times'][existing_idx]['time']:
                data['times'][existing_idx] = time_entry
            else:
                return jsonify({'error': 'New time is not faster than existing time'}), 400
        else:
            data['times'].append(time_entry)
        
        # Sort by event name then course
        data['times'].sort(key=lambda x: (x['event'], x.get('course', 'SCY')))
        
        if not save_data(data):
            return jsonify({'error': 'Failed to save data'}), 500
        
        return jsonify({'success': True})
    
    except KeyError as e:
        return jsonify({'error': f'Missing field: {e}'}), 400
    except ValueError as e:
        return jsonify({'error': f'Invalid value: {e}'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/times/<event>/<course>', methods=['DELETE'])
def delete_time(event, course):
    """Delete a time"""
    try:
        data = load_data()
        if data is None:
            return jsonify({'error': 'Failed to load data'}), 500
        
        original_count = len(data['times'])
        data['times'] = [t for t in data['times'] 
                        if not (t['event'] == event and t.get('course', 'SCY') == course)]
        
        if len(data['times']) == original_count:
            return jsonify({'error': 'Event not found'}), 404
        
        if not save_data(data):
            return jsonify({'error': 'Failed to save data'}), 500
        
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def main():
    """Main entry point"""
    print("="*50)
    print("Swim Times Web Entry Interface")
    print("="*50)
    print(f"Data file: {DATA_FILE}")
    print("")
    print("Starting server...")
    print("Local access: http://localhost:5000")
    print("Network access: http://<raspberry-pi-ip>:5000")
    print("")
    print("Press Ctrl+C to stop")
    print("="*50)
    
    app.run(host='0.0.0.0', port=5000, debug=False)

if __name__ == '__main__':
    main()
