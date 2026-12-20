# 開発ロードマップ

[English](docs/en/roadmap.md)

現在はPhase 1の基礎開発中です。安定版のリリース時期は未確定です。

- [x] Phase 0：設計資料の公開、AGPL-3.0-only採用
- [ ] Phase 0残項目：ガバナンス、脅威モデル、受入条件の確定
- [x] Phase 1基礎：認証付き機器台帳UI/API、SQLite、許可範囲内の手動TCP疎通確認、操作履歴、Docker構成、自動テスト、日本語UI
- [ ] Phase 1 Self-Hosted Alpha：機器自動検出、読み取り専用SSH/SNMP/API Driver、基本WebUI、再現可能なデプロイと検証
- [ ] Phase 2 統合インフラ管理：トポロジー、VLAN/IPAM、テレメトリー、設定バックアップ、制御された設定変更、物理サーバーと仮想化管理
- [ ] Phase 3 HC Cloud Beta：アウトバウンドConnector、複数拠点、テナント分離、認証、更新・復旧試験
- [ ] Phase 4 コミュニティ：バージョン管理されたDriver SDK、Pluginエコシステム、対応機器表、外部開発者の参加
- [ ] Phase 5 AI支援：任意の障害診断支援・人間の承認付き自動化

リリースには導入手順、再現可能なテスト、明示的な対応機器表、セキュリティレビュー、復旧検証を必要とします。クラウド料金とリリース時期は未確定です。
