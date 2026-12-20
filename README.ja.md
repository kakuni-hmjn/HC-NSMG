# HC-NSMG — Network Server Management

[English](README.md)

HCが主導する、メーカーや機種に依存しないネットワーク・サーバー統合管理プラットフォームです。

**現在の開発段階：0.1.0-dev / 実験的Self-Hosted基盤（2026年12月20日）**。動作する最小実装を公開していますが、本番利用向けではありません。

## 提供形態

- **Self-Hosted**：利用者自身のサーバーに管理基盤を設置。自由な改造・拡張、データの自己管理、更新時期の選択を目指します。HCアカウントに依存しない運用を予定しています。
- **HC Cloud**：HCが管理基盤をホストし、更新・保守を担当。専用管理サーバーの設置は不要です。閉域機器へのアクセスには既存端末などで動作する軽量Connectorを想定します。任意のコード改造や拡張には制約があります。

## 試用方法

Python 3.12またはDocker Composeを用意し、以下を実行します。

```sh
git clone https://github.com/kakuni-hmjn/HC-NSMG.git
cd HC-NSMG
cp .env.example .env
# .env に独自の24文字以上のパスワードを設定
# 必要な場合のみ NSMG_ALLOWED_CIDRS に管理を許可したCIDRを設定
docker compose up -d --build
```

http://127.0.0.1:8080 にアクセスし、ユーザー名 admin と設定したパスワードで認証します。外部に直接公開しないでください。Dockerを使わない場合の起動方法は[英語版](README.md)を参照してください。

実装済み：認証付きWebUI、JSON API、SQLite機器台帳、許可範囲内の登録済みIPへの手動TCP疎通確認、操作履歴、読み取り専用Driverの最小インターフェース。自動検出・機種固有SSH/SNMP/APIドライバー・HC Cloudは未実装です。

## 目標

機器自動検出、インベントリ、物理・論理トポロジー、VLAN/IPAM、監視、設定差分・バックアップ、承認付き変更、物理サーバー・仮想化管理、Driver SDKによる拡張。

[設計](ARCHITECTURE.md) | [ロードマップ](ROADMAP.md) | [対応候補](docs/device-support.md) | [セキュリティ](SECURITY.md) | [参加方法](CONTRIBUTING.md)

ライセンスは [GNU AGPL-3.0-only](LICENSE) です。
