# SiYuan API 使用示例

> [!info] 使用说明
> - SiYuan 内置 REST API，默认地址 `http://127.0.0.1:6806`
> - 所有 API 均接收 JSON 格式请求体，返回 JSON 格式响应
> - Token 在 `设置 → 关于 → API Token` 中获取
> - 需要先在设置中启用"API"服务
> - 以下示例使用 `curl` 命令，也可用 Python/JavaScript 调用

---

## 通用请求格式

```bash
# API 基础地址
BASE_URL="http://127.0.0.1:6806"
# API Token（从 SiYuan 设置中获取）
TOKEN="your-api-token-here"

# 通用请求函数
api_call() {
  curl -s -X POST "${BASE_URL}/api/$1" \
    -H "Authorization: Token ${TOKEN}" \
    -H "Content-Type: application/json" \
    -d "$2"
}
```

---

## 1. 创建笔记本

**端点**：`POST /api/notebook/createNotebook`

```bash
api_call "notebook/createNotebook" '{
  "name": "我的知识库"
}'
```

**响应**：

```json
{
  "code": 0,
  "msg": "",
  "data": {
    "notebook": {
      "id": "20231215xxxx",
      "name": "我的知识库"
    }
  }
}
```

### 列出所有笔记本

```bash
api_call "notebook/lsNotebooks" '{}'
```

---

## 2. 创建文档

**端点**：`POST /api/filetree/createDoc`

```bash
api_call "filetree/createDoc" '{
  "notebook": "{notebook_id}",
  "path": "/{folder_path}/{document_name}.sy",
  "title": "{document_title}",
  "markdown": "# {document_title}\n\n这是文档内容。"
}'
```

**响应**：

```json
{
  "code": 0,
  "msg": "",
  "data": {
    "path": "/20231215xxxx/{folder_path}/{document_name}.sy"
  }
}
```

### 创建子文档

```bash
api_call "filetree/createDoc" '{
  "notebook": "{notebook_id}",
  "path": "/模块1/子文档1.sy",
  "title": "子文档1",
  "markdown": "## 概述\n\n子文档内容..."
}'
```

### 删除文档

```bash
api_call "filetree/removeDoc" '{
  "notebook": "{notebook_id}",
  "path": "/{document_path}.sy"
}'
```

---

## 3. 设置块属性

**端点**：`POST /api/attr/setBlockAttrs`

```bash
# 为指定块设置属性
api_call "attr/setBlockAttrs" '{
  "id": "{block_id}",
  "attrs": {
    "type": "concept",
    "tags": "frontend, react",
    "status": "active",
    "maturity": "growing"
  }
}'
```

### 获取块属性

```bash
api_call "attr/getBlockAttrs" '{
  "id": "{block_id}"
}'
```

### 批量设置属性

```bash
api_call "attr/setBlockAttrs" '{
  "id": "{block_id}",
  "attrs": {
    "custom-style": "color: blue;",
    "memo": "重要笔记"
  }
}'
```

---

## 4. 搜索内容

**端点**：`POST /api/search/fullTextSearchBlock`

```bash
api_call "search/fullTextSearchBlock" '{
  "query": "{search_keyword}"
}'
```

**响应**：

```json
{
  "code": 0,
  "msg": "",
  "data": {
    "blocks": [
      {
        "id": "20231215xxxxx",
        "content": "包含关键词的内容...",
        "hpath": "/模块1/文档名",
        "type": "p"
      }
    ]
  }
}
```

### 按条件搜索块

```bash
api_call "search/searchBlock" '{
  "query": "{keyword}",
  "types": {
    "document": true,
    "heading": true,
    "list": true,
    "codeBlock": true,
    "table": true
  }
}'
```

### 通过 SQL 查询

```bash
api_call "querySQL" '{
  "stmt": "SELECT * FROM blocks WHERE type = '\''d'\'' AND box = '\''{notebook_id}'\'' LIMIT 10"
}'
```

---

## 5. 导出为 Markdown

**端点**：`POST /api/export/exportMdContent`

```bash
# 导出单个文档为 Markdown
api_call "export/exportMdContent" '{
  "id": "{document_block_id}"
}'
```

### 导出整个笔记本

```bash
api_call "export/exportNotebook" '{
  "notebook": "{notebook_id}",
  "to": "/path/to/export/directory"
}'
```

### 导出带资源文件的文档

```bash
api_call "filetree/exportMd" '{
  "id": "{document_block_id}",
  "path": "/path/to/save/directory"
}'
```

---

## 6. 从 Markdown 导入

**端点**：`POST /api/import/importMd`

```bash
# 导入单个 Markdown 文件
api_call "import/importMd" '{
  "notebook": "{notebook_id}",
  "path": "/import/target/path.sy",
  "markdown": "# 标题\n\n从 Markdown 导入的内容。"
}'
```

### 导入包含属性的 Markdown

```bash
api_call "import/importMd" '{
  "notebook": "{notebook_id}",
  "path": "/模块1/导入文档.sy",
  "markdown": "---\ntype: concept\ntags: [frontend, react]\nstatus: active\n---\n\n# 导入的文档\n\n内容..."
}'
```

---

## 7. 常用补充 API

### 获取文档内容

```bash
api_call "block/getBlockKramdown" '{
  "id": "{document_block_id}"
}'
```

### 重命名文档

```bash
api_call "filetree/renameDoc" '{
  "notebook": "{notebook_id}",
  "path": "/old/path.sy",
  "title": "新文档名"
}'
```

### 移动文档

```bash
api_call "filetree/moveDoc" '{
  "fromNotebook": "{from_notebook_id}",
  "fromPath": "/old/path.sy",
  "toNotebook": "{to_notebook_id}",
  "toPath": "/new/path.sy"
}'
```

### 获取系统信息

```bash
api_call "system/getVersion" '{}'
```

### 获取所有标签

```bash
api_call "attr/getTagAttrs" '{}'
```

---

## Python 调用示例

```python
import requests

BASE_URL = "http://127.0.0.1:6806"
TOKEN = "your-api-token"

HEADERS = {
    "Authorization": f"Token {TOKEN}",
    "Content-Type": "application/json"
}

def api(endpoint, data=None):
    resp = requests.post(f"{BASE_URL}/api/{endpoint}", json=data or {}, headers=HEADERS)
    result = resp.json()
    if result["code"] != 0:
        raise Exception(f"API Error: {result['msg']}")
    return result["data"]

# 创建文档
doc = api("filetree/createDoc", {
    "notebook": "notebook_id",
    "path": "/test/imported.sy",
    "title": "Python 创建的文档",
    "markdown": "# Hello\n\n通过 API 创建。"
})
print(doc)

# 设置属性
api("attr/setBlockAttrs", {
    "id": "block_id",
    "attrs": {"type": "concept", "status": "draft"}
})

# SQL 查询
result = api("querySQL", {
    "stmt": "SELECT content, updated FROM blocks WHERE type='d' LIMIT 5"
})
for item in result[0]:
    print(item)
```
