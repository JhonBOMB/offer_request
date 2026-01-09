import olefile
import sys

def read_doc(file_path):
    try:
        if not olefile.isOleFile(file_path):
            print("不是一个有效的 OLE 文件 (.doc)")
            return
        
        ole = olefile.OleFileIO(file_path)
        if ole.exists('WordDocument'):
            # 这里只是尝试简单提取，.doc 内部结构复杂
            # 真正的解析需要处理复杂的二进制偏移，但有时直接读取流能看到内容
            with ole.openstream('WordDocument') as stream:
                content = stream.read()
                # 尝试用 utf-16 编码读取（Word 常用）
                try:
                    text = content.decode('utf-16', 'ignore')
                    print("--- 提取内容 (UTF-16) ---")
                    print(text[:2000]) # 限制输出长度
                except:
                    text = content.decode('utf-8', 'ignore')
                    print("--- 提取内容 (UTF-8) ---")
                    print(text[:2000])
        else:
            print("找不到 WordDocument 流")
        ole.close()
    except Exception as e:
        print(f"读取失败: {e}")

if __name__ == "__main__":
    read_doc(r'c:\Users\jion\OneDrive\桌面\作业\didaima\1.doc')
