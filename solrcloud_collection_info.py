import streamlit as st
import requests
import pandas as pd
import datetime
import dateutil.parser
import os
from os.path import join, dirname
from dotenv import load_dotenv

def getCoreInfo(url, core_name):
    index = requests.get(url).json()['status'][core_name]['index']
    core = {
            'numDocs':index['numDocs'],
            'lastModified':index.get('lastModified'),
            'sizeInBytes':index['sizeInBytes'],
    }
    return core
    
def core_totalling(core_info):
    num_docs = 0
    sizeInBytes = 0
    last_modified = dateutil.parser.parse('2001-01-01T00:00:00Z')
    for core in core_info:
        for key, value in core.items():
            if key == 'numDocs':
                num_docs += int(value)
            elif key == 'sizeInBytes':
                sizeInBytes += int(value)
            elif key == 'lastModified':
                if value:
                    last_modified_new = dateutil.parser.parse(value).astimezone(JST)
                    if last_modified_new > last_modified:
                        last_modified = last_modified_new
    return num_docs, sizeInBytes, last_modified

def collection_info(site):
    b2kb = 1024
    solrcloud = []
    response = requests.get('http://' + site + '/solr/admin/collections?action=CLUSTERSTATUS')
    collections = response.json()['cluster']['collections']
    collections = {k: collections[k] for k in sorted(collections.keys())}
    for name, collection in collections.items():
        collection_url = 'http://' + site + '/solr/#/' + name + '/query'
        alias = '-'
        if 'aliases' in collection:
            alias = ', '.join(collection['aliases'])

        shards = collection['shards']
        core_info = []
        for shard_name, shard in shards.items():
            for core_name, replica in shard['replicas'].items():
                if replica.get('leader') == 'true':
                    leader_url = replica['base_url'] + '/admin/cores?action=STATUS&core=' + replica['core']
                    core_info.append(getCoreInfo(leader_url, replica['core']))

        num_docs, sizeInBytes, last_modified = core_totalling(core_info)
        last_modified = last_modified.isoformat()
        if last_modified == '2001-01-01T00:00:00+00:00':
            last_modified = '-'

        if sizeInBytes < b2kb:
            size = str(sizeInBytes) + ' B'
        elif sizeInBytes < (b2kb ** 2):
            size = str(round(sizeInBytes / b2kb,2)) + ' KB'
        elif sizeInBytes < (b2kb ** 3):
            size = str(round(sizeInBytes / (b2kb ** 2),2)) + ' MB'
        else:
            size = str(round(sizeInBytes / (b2kb ** 3),2)) + ' GB'

        solrcloud.append({
            'コレクション':collection_url,
            'エイリアス':alias,
            '状態':collection['health'],
            'シャード数':len(shards.items()),
            'ドキュメント数':num_docs,
            'ファイルサイズ計': size,
            '最終更新日':last_modified
        })

    df = pd.DataFrame(solrcloud)
    numRows = df.shape[0]
    st.dataframe(df, column_config={
        "コレクション": st.column_config.LinkColumn('コレクション', display_text="http://" + site + "/solr/#/(.*?)/query")
        },
        height=(numRows + 1) * 35 + 3
    )

### main
dotenv_path = join(dirname(__file__), 'config/.env')
load_dotenv(dotenv_path)
JST = datetime.timezone(datetime.timedelta(hours=+9), 'JST')
st.set_page_config(
        page_title="SolrCloud コレクションの情報",
        layout="wide"
)
st.title("SolrCloud コレクションの情報")
st.write('本ページがリクエストされた時点の情報です。最新の情報を得るにはページをリロードしてください。')
st.markdown('## example')
collection_info(os.getenv("EXAMPLE_SITE"))
