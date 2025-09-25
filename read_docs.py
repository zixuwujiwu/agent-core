#!/usr/bin/env python3
"""
读取 Word 文档内容的脚本
"""

import os
from pathlib import Path

def read_doc_files(directory):
    """读取目录中的所有 Word 文档"""
    doc_dir = Path(directory)
    
    if not doc_dir.exists():
        print(f"目录不存在: {directory}")
        return
    
    print(f"📁 读取目录: {directory}")
    print("=" * 50)
    
    # 获取所有 .doc 文件
    doc_files = list(doc_dir.glob("*.doc"))
    
    if not doc_files:
        print("未找到 .doc 文件")
        return
    
    for doc_file in sorted(doc_files):
        print(f"\n📄 文件: {doc_file.name}")
        print("-" * 30)
        
        try:
            # 尝试使用 python-docx 读取
            from docx import Document
            doc = Document(doc_file)
            
            content = []
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    content.append(paragraph.text.strip())
            
            if content:
                print("\n".join(content))
            else:
                print("文档内容为空或无法读取")
                
        except ImportError:
            print("需要安装 python-docx: pip install python-docx")
        except Exception as e:
            print(f"读取失败: {e}")
            print("尝试使用其他方法...")
            
            # 尝试使用 antiword 或其他工具
            try:
                import subprocess
                result = subprocess.run(['antiword', str(doc_file)], 
                                      capture_output=True, text=True, encoding='utf-8')
                if result.returncode == 0:
                    print(result.stdout)
                else:
                    print("无法读取此文档格式")
            except FileNotFoundError:
                print("需要安装 antiword 工具")
            except Exception as e2:
                print(f"备用方法也失败: {e2}")

if __name__ == "__main__":
    doc_directory = r"C:\Users\Administrator\Desktop\agent"
    read_doc_files(doc_directory)
