import streamlit as st
from dotenv import load_dotenv
import os
import pandas as pd
import datetime
from pymongo import  MongoClient

load_dotenv('../.env')

MONGO_DB_URI = os.environ.get('MONGO_DB_URI')
MONGO_DB_NAME = os.environ.get('DATABASE_NAME')
client = MongoClient(MONGO_DB_URI)
db = client[MONGO_DB_NAME]


st.set_page_config(
    page_title="ROCK",
    page_icon="🧊",
    layout="wide",
    initial_sidebar_state="expanded",
)

def highlight_row(row):
    conclusion = str(row['conclusion']).lower()
    status = str(row['status']).lower()
    if conclusion == 'failure':
        color = 'red'
    elif conclusion == 'success':
        color = 'green'
    elif  conclusion == 'unknown' and status == 'in_progress':
        color = 'yellow'
    else:
        color = 'grey'
    return [f'color: {color}'] * len(row)

def format_date(date_str:str):
    date = datetime.datetime.strptime(date_str, '%Y-%m-%dT%H:%M:%SZ')
    return date.strftime('%d-%m-%Y')

def process_runs(workflow_id):
    collection = db['runs']
    docs = collection.find({'path' : f".github/workflows/{workflow_id}"})
    columns = ['id', 'conclusion', 'status', 'created_at']
    run_ids = list(map( lambda doc:[ format_date(doc[i]) if i=='created_at' else doc[i]  for i in columns] ,docs))
    df = pd.DataFrame(run_ids, columns=columns,  index=list(range(1,len(run_ids)+1)))
    df = df.fillna('unknown')    
    df = df.style.apply(highlight_row, axis=1)  
    st.dataframe(df)

def process_jobs(workflow_name):
    jobs_collection = db['jobs']
    docs = jobs_collection.find({"workflow_name": workflow_name})
    columns = ['name', 'run_id', 'conclusion' , 'created_at']
    jobs_data = list(map( lambda doc:{ i:doc[i]  for i in columns} ,docs))
    data_dict = {}
    gfx_cols = []
    for job_data in jobs_data:
        if 'gfx' not in job_data['name']:
            continue
        gfx_name = str(job_data['name']).split('::')[0]
        if gfx_name not in gfx_cols: gfx_cols.append(gfx_name)
        run_id = job_data['run_id']
        data_dict[run_id] = data_dict.get(run_id, {})
        if 'Run_Date' not in data_dict[run_id]: data_dict[run_id]['Run_Date'] = format_date(job_data['created_at']) 
        data_dict[run_id][gfx_name] = job_data['conclusion']
    mapping = {
        "success": "✅",
        "failure": "❌",
        "in_progress": "⏳",
        "unknown": "❓",
        None: "⚪"
    }
    df = pd.DataFrame.from_dict(data_dict, orient='index')
    df['Run_Date'] = pd.to_datetime(
        df['Run_Date'],
        format='%d-%m-%Y',
        errors='coerce'
    )
    df = df.sort_values(by=['Run_Date'], ascending=False)
    df['Run_Date'] = df['Run_Date'].dt.strftime('%d-%m-%Y')
    df.index.name = 'Run_Id'
    df.fillna('unknown')
    df = df.replace(mapping)
    st.dataframe(df)

col1, col2 = st.columns([1,3])

with col1:
    option = st.selectbox("Select Workflow!!",
                [
                    "release_portable_linux_packages.yml",
                    "release_windows_packages.yml",
                ],
                format_func= lambda x : x.split('.')[0],
                key='workflow_id')


with col2:
    workflow_id_map = {
        "release_portable_linux_packages.yml" : 'Linux ROCm',
        "release_windows_packages.yml": 'Windows ROCm',
    }
    workflow_name_map = {
        "release_portable_linux_packages.yml" : 'Release portable Linux packages (default, nightly)',
        "release_windows_packages.yml": 'Release Windows packages (default, nightly)',
    }
    st.header(workflow_id_map[option])
    st.write(option)
    process_jobs(workflow_name_map[option])
    st.divider()
    process_runs(option)


