## 起動（MVP）

### 1) Docker起動

ターミナルで以下のコマンドを実行する:

```bash
docker compose up --build
```

これにより、以下の仕様でコンテナを立てることができる:

- gcs-core: http://localhost:8000/health
- ws: ws://localhost:8001/ws

### 2) Electron起動

別ターミナルで以下のコマンドを実行する:

```bash
cd apps/desktop
npm i
npm start
```

画面に state が流れてきたら成功。
