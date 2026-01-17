from pydub import AudioSegment
import os
import re

# ---------------- 配置 ----------------
INPUT_DIR = "audio"           # mp3 文件夹（文件名必须是 数字.mp3）
OUTPUT_MP3 = "pte-rs.mp3"     # 合并后的 mp3
OUTPUT_SQL = "pte-rs.sql"     # 输出 SQL 文件

start_item_id = 13394         # 起始 SQL id
article_id = 289                # 固定 article_id

TRANSCRIPT_FILE = "transcript.js"

# ---------------- SQL 安全转义 ----------------
def escape_sql(text: str) -> str:
    r"""
    SQL 字符串安全转义
    - '  -> ''
    - \  -> \\
    - 换行符 -> 空格
    """
    if not text:
        return ""
    text = text.replace("\\", "\\\\")
    text = text.replace("'", "''")
    text = text.replace("\n", " ").replace("\r", " ")
    return text

# ---------------- 读取 transcript.js ----------------
with open(TRANSCRIPT_FILE, "r", encoding="utf-8") as f:
    js_content = f.read()

texts = re.findall(r'text\s*:\s*"([^"]*)"', js_content)
if not texts:
    raise ValueError("No text found in transcript.js")

# ---------------- 读取并按数字排序 mp3 ----------------
files = sorted(
    (f for f in os.listdir(INPUT_DIR) if f.endswith(".mp3")),
    key=lambda x: int(os.path.splitext(x)[0])
)

# 校验文件名是否合法
for f in files:
    if not os.path.splitext(f)[0].isdigit():
        raise ValueError(f"Invalid mp3 filename (must be numeric): {f}")

# ---------------- 合并音频并生成 SQL ----------------
merged = AudioSegment.empty()
sql_statements = []
current_ms = 0

max_len = max(len(files), len(texts))

if len(files) != len(texts):
    print(f"Warning: mp3 files = {len(files)}, transcript texts = {len(texts)}")
    print(f"Aligning to {max_len} items using placeholders if needed.")

for i in range(max_len):
    # ---- 音频处理 ----
    if i < len(files):
        path = os.path.join(INPUT_DIR, files[i])
        audio = AudioSegment.from_mp3(path)
        start_ms = current_ms
        merged += audio
        end_ms = start_ms + len(audio)
        current_ms = end_ms
    else:
        # transcript 多于 mp3，用 3 秒占位
        print(f"Warning: missing mp3 for transcript index {i}, using 3000ms placeholder.")
        start_ms = current_ms
        end_ms = start_ms + 3000
        current_ms = end_ms

    # ---- 文本处理 ----
    if i < len(texts):
        text = texts[i]
    else:
        text = "[No transcript]"

    text = escape_sql(text)

    # ---- SQL ----
    sql = (
        f"INSERT INTO `cambridge_listening_item` "
        f"VALUES ({start_item_id},{article_id},'',{end_ms},'{text}',1,{start_ms});"
    )

    sql_statements.append(sql)
    start_item_id += 1

# ---------------- 导出合并 mp3 ----------------
merged.export(OUTPUT_MP3, format="mp3")
print(f"Merged MP3 saved: {OUTPUT_MP3}")

# ---------------- 导出 SQL ----------------
with open(OUTPUT_SQL, "w", encoding="utf-8") as f:
    f.write("\n".join(sql_statements))

print(f"SQL saved: {OUTPUT_SQL}")
print("Done.")
