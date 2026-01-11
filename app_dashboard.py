from flask import Flask, render_template, send_from_directory
import os

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/geojson')
def geojson():
    return send_from_directory('output_sparse', 'detections_sparse.geojson')

@app.route('/heatmap')
def heatmap():
    return send_from_directory('output_sparse', 'heatmap_clusters.json')

if __name__ == '__main__':
    app.run(debug=True)
