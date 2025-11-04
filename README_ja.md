# MCP Limitless Server

[English version](README.md)

[Limitless AI](https://app.limitless.ai/) のAPI用のMCP（Model Context Protocol）サーバーです。このサーバーは、MCP互換クライアントを通じてLimitlessのライフログとチャットと対話するためのツールを提供します。PythonとMCP SDKで構築されています。

## 機能

- **ライフログ管理**: ライフログエントリの取得、検索、削除
- **チャット管理**: チャット会話の取得と削除
- **柔軟なフィルタリング**: 日付/時間範囲、検索クエリ、ページネーションなどのサポート
- **Dockerサポート**: Dockerコンテナとして実行
- **uvxサポート**: Dockerなしで`uvx`を使用して実行

## 前提条件

- Python 3.10以上
- Docker（オプション、Dockerベースの使用の場合）
- Limitless APIキー（[APIキーの取得方法](#apiキーの取得方法)を参照）

## インストール

### Dockerを使用する場合（推奨）

1. Dockerイメージをビルド:
```bash
docker build -t mcp-limitless-server .
```

2. サーバーを実行:
```bash
docker run -it --rm -e LIMITLESS_API_KEY=your-api-key-here mcp-limitless-server
```

### uvxを使用する場合（Docker不要）

`uvx`を使用してインストールおよび実行:

```bash
uvx mcp-limitless-server --api-key your-api-key-here
```

または、ソースからインストール:

```bash
pip install -e .
```

次に実行:

```bash
python -m mcp_limitless_server
```

`LIMITLESS_API_KEY`環境変数を設定してください:

```bash
export LIMITLESS_API_KEY=your-api-key-here
python -m mcp_limitless_server
```

## APIキーの取得方法

1. [Limitless AI](https://app.limitless.ai/)にアクセス
2. アカウントにサインイン
3. API設定ページに移動
4. 新しいAPIキーを生成
5. APIキーをコピーし、`LIMITLESS_API_KEY`環境変数として使用するか、パラメータとして渡してください

## MCPクライアントの設定

### Claude Desktop

Claude Desktopの設定ファイルに以下を追加してください:

**macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
**Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

```json
{
  "mcpServers": {
    "limitless": {
      "command": "docker",
      "args": [
        "run",
        "-i",
        "--rm",
        "-e",
        "LIMITLESS_API_KEY=your-api-key-here",
        "mcp-limitless-server"
      ]
    }
  }
}
```

uvx（Docker不要）の場合:

```json
{
  "mcpServers": {
    "limitless": {
      "command": "uvx",
      "args": [
        "mcp-limitless-server",
        "--api-key",
        "your-api-key-here"
      ]
    }
  }
}
```

## 利用可能なツール

### ライフログ

- **get_lifelogs**: オプションのフィルタリングを使用してライフログのリストを取得
  - 日付/時間フィルタリング、検索、ページネーションなどをサポート
  - デフォルトでは軽量なデータ（タイトルとメタデータのみ）を返してレスポンスサイズを削減
  - パラメータ: `timezone`, `date`, `start`, `end`, `cursor`, `direction`, `include_markdown`（デフォルト: False）, `include_headings`（デフォルト: True）, `is_starred`, `limit`（デフォルト: 100、最大: 100）, `include_contents`（デフォルト: False）, `search`

- **get_lifelog**: IDで単一のライフログエントリを取得
  - パラメータ: `lifelog_id`（必須）, `timezone`, `include_markdown`, `include_headings`, `include_contents`

- **delete_lifelog**: IDでライフログエントリを削除
  - パラメータ: `lifelog_id`（必須）

### チャット

- **get_chats**: チャット（ask-ai会話）のリストを取得
  - ページネーションとフィルタリングをサポート
  - パラメータ: `cursor`, `direction`, `limit`, `timezone`, `is_scheduled`, `global_prompt_id`

- **get_chat**: IDで単一のチャットを取得
  - パラメータ: `chat_id`（必須）, `timezone`

- **delete_chat**: IDでチャットを削除
  - パラメータ: `chat_id`（必須）

### オーディオ

- **download_audio**: 特定の時間範囲のPendantからのオーディオをOgg Opusファイルとしてダウンロード
  - リクエストする時間範囲は2時間（7,200,000 ms）以下である必要があります
  - Base64エンコードされたオーディオデータを返します
  - パラメータ: `start_ms`（必須）, `end_ms`（必須）, `audio_source`（デフォルト: "pendant"）

## API仕様

このMCPサーバーは、以下のドキュメントに記載されているLimitless APIを実装しています:
- [Limitless開発者ドキュメント](https://www.limitless.ai/developers)
- [OpenAPI仕様](https://www.limitless.ai/openapi.yml)

### レート制限

Limitless APIはレート制限を実装しています:
- **デフォルトのレート制限**: APIキーごとに1分あたり180リクエスト
- **レート制限レスポンス**: 超過時に429 Too Many Requestsとリトライ情報を返します

## 開発

### セットアップ

1. リポジトリをクローン:
```bash
git clone <repository-url>
cd mcp-limitless-server
```

2. 依存関係をインストール:
```bash
pip install -r requirements-dev.txt
```

### テストの実行

```bash
pytest
```

### リンティング

```bash
ruff check .
```

### フォーマット

```bash
ruff format .
```

## プロジェクト構造

```
mcp-limitless-server/
├── src/
│   └── mcp_limitless_server/
│       ├── __init__.py
│       ├── __main__.py
│       ├── client.py          # Limitless APIクライアント
│       ├── models.py          # データモデル
│       └── server.py          # MCPサーバー実装
├── tests/
│   ├── test_client.py
│   └── test_server.py
├── Dockerfile
├── pyproject.toml
├── requirements.txt
├── README.md
└── README_ja.md
```

## ライセンス

MIT License

