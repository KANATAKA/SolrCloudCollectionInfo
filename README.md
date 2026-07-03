# SolrCloudCollectionInfo
SolrCloudのコレクション情報一覧画面

## 使用技術
<p style="display: inline">
<img src="https://img.shields.io/badge/-Python-F2C63C.svg?logo=python&style=for-the-badge">
<img src="https://img.shields.io/badge/Framework-Streamlit-red?style=for-the-badge&logo=streamlit">
</p>

## プロジェクトについて

インデックス型検索エンジンの[Apache Solr](https://solr.apache.org/)には強力な管理画面がついていますが、クラスタ構成のSolrCloudが標準になってからというもの、各コレクションのドキュメント数や最終更新日時を把握しずらくなっていたので、コレクションの概況を一覧できる画面を作成しました。

config/.env に設定した対象ホストについて、コレクション、エイリアス、状態、シャード数、ドキュメント数、ファイルサイズ計、最終更新日を表形式で出力します。  
Streamlitを使用しているので、表はカラムごとにソート出来、エイリアスが付与されているコレクションを固めて見るなどできます。

## 環境

| 言語・フレームワーク | バージョン |
| -------------------- | ---------- |
| Python               | 3.12.8     |
| Streamlit            | 1.48.1     |

## 起動方法

ウェブサーバー化にStreamlitを使っているので、steamlit runで起動してください。

```
streamlit run solrcloud_collection_info.py
```

## デーモン化の例

systemdでデーモン化した場合の例です。.venvで仮想環境を作成しています。

/etc/systemd/system/solrcloudcollectioninfo.service

```
[Unit]
Description=SolrCloud Collection Info
After=network.target

[Service]
Type=simple
WorkingDirectory=/user/local/SolrCloudCollectionInfo
ExecStart=/user/local/SolrCloudCollectionInfo/.venv/bin/streamlit run /user/local/SolrCloudCollectionInfo/solrcloud_collection_info.py
Restart = on-failure

[Install]
WantedBy=multi-user.target

```
