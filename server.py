#!/usr/bin/env python3
from flask import Flask, jsonify, request, send_file
import boto3
import re

app = Flask(__name__)
S3_BUCKET = 'pra-wise-kb'
S3_BASE = 'WISE/Bad-Debt-Experiment/Output/04-Executive-Summary/'
s3 = boto3.client('s3')

@app.route('/')
def index():
    return send_file('harmony_viewer.html')

@app.route('/api/weeks')
def get_weeks():
    try:
        weeks = []
        response = s3.list_objects_v2(Bucket=S3_BUCKET, Prefix=S3_BASE, Delimiter='/')
        if 'CommonPrefixes' in response:
            for prefix in response['CommonPrefixes']:
                folder = prefix['Prefix'].rstrip('/')
                match = re.search(r'complete_insights_(\d{4})_week_(\d+)', folder)
                if match:
                    year, week = match.groups()
                    weeks.append({'year': int(year), 'week': int(week)})
        weeks.sort(key=lambda x: (x['year'], x['week']), reverse=True)
        return jsonify(weeks)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/list-files')
def list_files():
    folder = request.args.get('folder')
    try:
        files = []
        if folder:
            # Specific folder requested
            prefix = f"{S3_BASE}{folder}/"
            response = s3.list_objects_v2(Bucket=S3_BUCKET, Prefix=prefix)
            if 'Contents' in response:
                for obj in response['Contents']:
                    if obj['Key'].endswith('.md'):
                        filename = obj['Key'].split('/')[-1]
                        files.append(filename)
        else:
            # No folder specified - return all files from all folders
            response = s3.list_objects_v2(Bucket=S3_BUCKET, Prefix=S3_BASE, Delimiter='/')
            if 'CommonPrefixes' in response:
                for prefix in response['CommonPrefixes']:
                    file_response = s3.list_objects_v2(Bucket=S3_BUCKET, Prefix=prefix['Prefix'])
                    if 'Contents' in file_response:
                        for obj in file_response['Contents']:
                            if obj['Key'].endswith('.md'):
                                filename = obj['Key'].split('/')[-1]
                                files.append(filename)
        return jsonify(files)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/read-file')
def read_file():
    filename = request.args.get('path')
    if not filename:
        return 'Missing path parameter', 400
    try:
        match = re.match(r'^(.+?)_week_(\d+)_(\d+)\.md$', filename)
        if not match:
            return 'Invalid filename format', 400
        prefix_cohort, week, year = match.groups()
        folder = f"{S3_BASE}complete_insights_{year}_week_{week}/"
        key = f"{folder}{prefix_cohort}_week_{week}_{year}.md"
        obj = s3.get_object(Bucket=S3_BUCKET, Key=key)
        content = obj['Body'].read().decode('utf-8')
        response = app.make_response(content)
        response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate, max-age=0'
        response.headers['Pragma'] = 'no-cache'
        response.headers['Expires'] = '0'
        response.headers['ETag'] = ''
        response.headers['Last-Modified'] = ''
        return response
    except Exception as e:
        return f'Error: {str(e)}', 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=9091, debug=False)
