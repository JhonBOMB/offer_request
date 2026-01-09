import olefile
import re

def clean_text(text):
    # 移除大量的连续空行和一些明显的二进制噪声
    # 过滤掉非打印字符，但保留换行和制表符
    text = "".join(c for c in text if c.isprintable() or c in "\n\r\t")
    # 替换多个换行为两个
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()

def convert_to_md(input_path, output_path):
    try:
        if not olefile.isOleFile(input_path):
            print("错误: 不是有效的 .doc 文件")
            return
        
        ole = olefile.OleFileIO(input_path)
        if not ole.exists('WordDocument'):
            print("错误: 找不到 WordDocument 流")
            return
            
        with ole.openstream('WordDocument') as stream:
            content = stream.read()
            # 尝试解码为 utf-16 (Word 常用)
            raw_text = content.decode('utf-16', 'ignore')
            cleaned_text = clean_text(raw_text)
            
            # 写入 Markdown
            with open(output_path, 'w', encoding='utf-8') as md_file:
                md_file.write(f"# 从 1.doc 转换的内容\n\n")
                md_file.write(cleaned_text)
                
        ole.close()
        print(f"成功: 已保存到 {output_path}")
    except Exception as e:
        print(f"转换失败: {e}")

if __name__ == "__main__":
    convert_to_md(r'c:\Users\jion\OneDrive\桌面\作业\didaima\1.doc', r'c:\Users\jion\OneDrive\桌面\作业\didaima\1.md')
