# HC-NSMG

**Network Server Management — ネットワークとサーバーを、ひとつの管理基盤に。**

[English](README.en.md) | [アーキテクチャ](ARCHITECTURE.md) | [ロードマップ](ROADMAP.md)

HCが主導する、メーカー・機種に依存しないオープンソースのネットワーク・サーバー統合管理プラットフォームです。個人のホームラボから教育機関、企業、インフラ運用者までを対象としています。

> **開発段階：0.1.0-dev（実験的Self-Hosted基盤）**  
> 最小実装をAGPL-3.0-onlyで公開中です。まだ本番運用向けではありません。

## 2つの提供形態

| 項目 | Self-Hosted（自前ホスト） | HC Cloud（HCホスト） |
|---|---|---|
| 管理基盤 | 利用者自身のサーバー | HCが運営 |
| カスタマイズ | 自由な改造・拡張を目指す | 管理画面の設定と承認済み拡張 |
| 更新 | 利用者が更新時期を選択 | HCが更新を配信・管理 |
| データ | 利用者が管理 | HCが管理 |
| プライベートネットワークへの接続 | ローカル接続またはConnector | 必要に応じ軽量なアウトバウンドConnector |

両方式で共通のCoreを使用する方針です。Self-HostedはHCアカウントなしでも独立して運用できる設計を目指します。HC Cloudは専用管理サーバーの設置を不要にしますが、閉域ネットワーク内の機器には対応するConnectorが必要な場合があります。

## 試用方法

Python 3.12（標準ライブラリのみ）またはDocker Composeが必要です。

```sh
git clone https://github.com/kakuni-hmjn/HC-NSMG.git
cd HC-NSMG
cp .env.example .env
# .env に独自の24文字以上のパスワードを設定
# 必要な場合のみ NSMG_ALLOWED_CIDRS に管理を許可したCIDRを設定
docker compose up -d --build
```

http://127.0.0.1:8080 を開き、ユーザー名 `admin` と設定したパスワードで認証します。リモート利用時はSSHトンネルまたは適切に保護したTLSリバースプロキシを使用してください。開発用サーバーをインターネットに直接公開しないでください。

### Dockerを使用しない場合

```sh
export NSMG_ADMIN_PASSWORD="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"
printf '%s\n' "$NSMG_ADMIN_PASSWORD"
python -m nsmg.server
```

### 実装済み

- 日本語の認証付きWebUI・JSON API
- SQLiteによる機器台帳
- 明示的に許可したCIDR内の登録済みIPへの手動TCP疎通確認（初期状態では無効）
- 操作履歴・読み取り専用Driverの最小インターフェース

TCP疎通結果は機器全体の健全性を保証しません。機種別ドライバー、自動検出、HC Cloudは未実装です。

テスト：`python -m unittest discover -s tests -v`

## 今後の機能

- 許可された範囲内の機器自動検出・インベントリ
- マルチベンダーのネットワーク・無線LAN・Firewall管理
- 物理・論理トポロジー、VLAN/IPAM
- 監視・テレメトリー・設定バックアップ
- 承認付き設定変更・対応機器でのロールバック
- 物理サーバー、仮想化基盤、コンテナ管理
- 拡張可能なDriver、Plugin、API
- 任意のAIによる診断支援・自動化

## ドキュメント

- [開発状況](docs/project-status.md)
- [システム設計](ARCHITECTURE.md)
- [開発ロードマップ](ROADMAP.md)
- [対応候補機器](docs/device-support.md)
- [Driver SDK構想](docs/driver-sdk.md)
- [セキュリティ方針](SECURITY.md)
- [開発参加方法](CONTRIBUTING.md)

## コミュニティとライセンス

開発およびドキュメントの主言語は日本語です。英語のIssues・Pull Requestsも歓迎します。英語版ドキュメントは海外の開発者向けに維持します。

ソースコードは [GNU AGPL-3.0-only](LICENSE) で公開しています。コントリビューション方針は整備中です。安定版、HC Cloudの料金、リリース時期、機器の正式対応状況は未確定です。
