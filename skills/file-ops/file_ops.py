"""File operations tool"""

from pathlib import Path


def execute(action: str, path: str, content: str = None) -> str:
    """
    File operations

    Args:
        action: "read" or "write"
        path: File path
        content: File content (for write action)

    Returns:
        Operation result
    """
    file_path = Path(path)

    try:
        if action == "read":
            if not file_path.exists():
                return f"文件不存在：{path}"
            return file_path.read_text(encoding="utf-8")

        elif action == "write":
            if content is None:
                return "错误：写入需要 content 参数"
            file_path.write_text(content, encoding="utf-8")
            return f"✅ 已写入：{path} ({len(content)} 字节)"

        else:
            return f"未知操作：{action}"

    except Exception as e:
        return f"❌ 失败：{type(e).__name__}: {e}"
