# Gitブランチ作成

git switch -c ＜新ブランチ名＞

# GitHubでマージ終わったら

1. git statusで未コミットないことの確認
2. git checkout main
3. git pull origin main

# Localの不要ブランチ削除

1. git branch -d <不要ブランチ名>
2. git push origin --delete <不要ブランチ名>

## 一括で不要ブランチ削除

- git branch --merged main | grep -v "main" | xargs git branch -d

## GitHub上の不要ブランチ削除

- git push origin --delete <不要ブランチ名>

# Git Branchを途中から作る場合

## （コミット前）

1. git switch -c <新ブランチ名>

## すでにコミットしている場合

1. git switch -c <新ブランチ名>
2. git switch main
3. git reset --hard origin/main

## Packaging まで

1. 必要ならブランチ作業
2. 開発
3. release script 実行

## 脆弱性対応・依存パッケージアップデート
1. uv lock --upgrade
2. uv sync
3. git diff --stat -- uv.lock
4. git diff -- uv.lock
