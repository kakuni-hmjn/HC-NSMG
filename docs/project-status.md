# HC-NSMG 開発状況

[English](en/project-status.md)

2026年12月21日 — 0.1.0-dev / 実験的Self-Hosted基盤

**確定方針**：メーカー非依存のネットワーク・サーバー統合管理、AGPL-3.0-only、自前ホストと将来のHC Cloud、主言語は日本語。

**実装済み**：Python標準ライブラリによるHTTP API、単一管理者認証、日本語のレスポンシブWebUI、SQLite機器台帳、許可範囲内の手動TCP疎通確認、操作履歴、Docker構成、読み取り専用Driver契約、自動テスト。

**検証状況**：日本語化後の再検証で19件のローカルPythonテストとJavaScript構文確認に成功。Dockerビルド、ブラウザでの表示確認、実ネットワーク機器との互換性は未確認です。

**未実装**：自動検出スキャン、SSH/SNMP/API Driver、定期監視、機器設定、クラウドConnector、複数ユーザー・テナント管理、HC Cloud。利用実績や本番運用可能性は保証していません。
