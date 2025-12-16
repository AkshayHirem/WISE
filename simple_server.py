from flask import Flask, jsonify, request, send_file
import boto3

app = Flask(__name__)
s3 = boto3.client('s3')

@app.route('/')
def index():
    return send_file('harmony_viewer.html')

@app.route('/api/list-files')
def list_files():
    files = []
    resp = s3.list_objects_v2(Bucket='pra-wise-kb', Prefix='WISE/Bad-Debt-Experiment/Output/04-Executive-Summary/', Delimiter='/')
    if 'CommonPrefixes' in resp:
        for prefix in resp['CommonPrefixes']:
            fr = s3.list_objects_v2(Bucket='pra-wise-kb', Prefix=prefix['Prefix'])
            if 'Contents' in fr:
                for obj in fr['Contents']:
                    if obj['Key'].endswith('.md'):
                        files.append(obj['Key'].split('/')[-1])
    return jsonify(files)

@app.route('/api/read-file')
def read_file():
    filename = request.args.get('path')
    resp = s3.list_objects_v2(Bucket='pra-wise-kb', Prefix='WISE/Bad-Debt-Experiment/Output/04-Executive-Summary/', Delimiter='/')
    if 'CommonPrefixes' in resp:
        for prefix in resp['CommonPrefixes']:
            key = prefix['Prefix'] + filename
            try:
                obj = s3.get_object(Bucket='pra-wise-kb', Key=key)
                return obj['Body'].read().decode('utf-8')
            except:
                continue
    return 'Not found', 404

if __name__ == '__main__':
    print('Starting server on http://localhost:8888')
    app.run(host='127.0.0.1', port=8888)
