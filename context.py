import os
import sys
import tkinter as tk
from tkinter import ttk, messagebox
import ctypes

# ================= 配置区域 =================

OUTPUT_FILE = 'context.md'

# 默认忽略的目录
DEFAULT_IGNORE_DIRS = {
    '.git', '.idea', '.vscode', '__pycache__', 'node_modules', 
    'venv', 'env', '.env', 'dist', 'build', 'target', 'bin', 'obj',
    'tmp', 'temp', 'logs', 'coverage', 'site-packages', '__MACOSX'
}

# 默认忽略的文件
DEFAULT_IGNORE_FILES = {
    '.DS_Store', 'package-lock.json', 'yarn.lock', 'go.sum', 
    'Cargo.lock', 'poetry.lock', 'composer.lock', 
    OUTPUT_FILE, os.path.basename(__file__)
}

# 默认忽略的扩展名
DEFAULT_IGNORE_EXT = {
    '.png', '.jpg', '.jpeg', '.gif', '.ico', '.svg', '.webp', '.bmp',
    '.pyc', '.pyo', '.pyd', '.exe', '.dll', '.so', '.dylib', '.class', 
    '.zip', '.tar', '.gz', '.7z', '.rar', '.pdf', '.doc', '.docx', 
    '.xls', '.xlsx', '.ppt', '.pptx', '.db', '.sqlite', '.sqlite3',
    '.mp4', '.mp3', '.wav', '.avi'
}

# 状态常量
STATE_UNCHECKED = 0
STATE_CHECKED = 1
STATE_PARTIAL = 2

# ================= 核心逻辑类 =================

class FileProcessor:
    def __init__(self, root_path):
        self.root_path = root_path
        self.selected_paths = set()

    def is_ignored_default(self, path, is_dir=False):
        name = os.path.basename(path)
        if is_dir:
            return name in DEFAULT_IGNORE_DIRS
        if name in DEFAULT_IGNORE_FILES:
            return True
        _, ext = os.path.splitext(name)
        return ext.lower() in DEFAULT_IGNORE_EXT

    def get_file_content(self, filepath):
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return f.read()
        except UnicodeDecodeError:
            try:
                with open(filepath, 'r', encoding='latin-1') as f:
                    return f.read()
            except:
                return "[Binary content skipped]"
        except Exception as e:
            return f"[Error: {str(e)}]"

    def generate_markdown(self, use_selection=False):
        out_path = os.path.join(self.root_path, OUTPUT_FILE)
        tree_content = "# Project Structure\n\n```text\n.\n"
        file_contents = []
        file_count = 0

        for root, dirs, files in os.walk(self.root_path):
            dirs.sort()
            files.sort()

            if not use_selection:
                dirs[:] = [d for d in dirs if not self.is_ignored_default(os.path.join(root, d), is_dir=True)]
            
            level = root.replace(self.root_path, '').count(os.sep)
            indent = '│   ' * (level)
            subindent = '├── '

            if root != self.root_path:
                tree_content += f"{indent[:-4]}├── {os.path.basename(root)}/\n"

            for f in files:
                abs_path = os.path.join(root, f)
                
                should_process = False
                if use_selection:
                    if abs_path in self.selected_paths:
                        should_process = True
                else:
                    if not self.is_ignored_default(abs_path):
                        should_process = True

                if should_process:
                    tree_content += f"{indent}{subindent}{f}\n"
                    rel_path = os.path.relpath(abs_path, self.root_path)
                    _, ext = os.path.splitext(f)
                    lang = ext.lstrip('.') if ext else 'text'
                    
                    content = self.get_file_content(abs_path)
                    block = f"# File: {rel_path}\n```{lang}\n{content}\n"
                    if not content.endswith('\n'): block += "\n"
                    block += "```\n\n"
                    
                    file_contents.append(block)
                    file_count += 1

        tree_content += "```\n\n---\n\n"
        
        try:
            with open(out_path, 'w', encoding='utf-8') as f:
                f.write(tree_content)
                for block in file_contents:
                    f.write(block)
            return True, file_count, out_path
        except Exception as e:
            return False, str(e), out_path

# ================= UI 界面类 (支持三态) =================

class SelectionUI:
    def __init__(self, root_dir, processor):
        self.root_dir = root_dir
        self.processor = processor
        self.root = tk.Tk()
        self.root.title("Select Files - Detail Mode")
        self.root.geometry("680x750")
        
        try: ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except: pass

        self.setup_ui()
        self.load_file_tree()

    def setup_ui(self):
        top = ttk.Frame(self.root, padding="10 10 10 5")
        top.pack(fill=tk.X)

        ttk.Label(top, text="Select files to include (Tri-state supported)", font=("Arial", 11, "bold")).pack(anchor=tk.W)
        
        legend = ttk.Frame(top)
        legend.pack(anchor=tk.W, pady=5)
        
        # 图例说明
        ttk.Label(legend, text="[x] Included", foreground="green", font=("Consolas", 10)).pack(side=tk.LEFT, padx=(0,10))
        ttk.Label(legend, text="[ ] Excluded", foreground="red", font=("Consolas", 10)).pack(side=tk.LEFT, padx=(0,10))
        ttk.Label(legend, text="[-] Partial", foreground="blue", font=("Consolas", 10)).pack(side=tk.LEFT)

        tree_frame = ttk.Frame(self.root)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        sb = ttk.Scrollbar(tree_frame)
        sb.pack(side=tk.RIGHT, fill=tk.Y)

        style = ttk.Style()
        style.configure("Treeview", font=("Consolas", 10)) # 等宽字体很重要
        
        self.tree = ttk.Treeview(tree_frame, selectmode="none", yscrollcommand=sb.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sb.config(command=self.tree.yview)

        self.tree.bind("<Button-1>", self.on_click)

        btns = ttk.Frame(self.root, padding="10")
        btns.pack(fill=tk.X)
        ttk.Button(btns, text="Generate", command=self.generate).pack(side=tk.RIGHT)
        ttk.Button(btns, text="Cancel", command=self.root.destroy).pack(side=tk.RIGHT, padx=10)

    def load_file_tree(self):
        # 定义三种状态的图标
        self.icons = {
            STATE_CHECKED: "[x] ",
            STATE_UNCHECKED: "[ ] ",
            STATE_PARTIAL: "[-] "
        }
        self.folder_icon = "+ "
        self.file_icon = "  "
        self.nodes = {} 

        def add_node(parent_node, current_path):
            try:
                items = os.listdir(current_path)
                # 排序
                items.sort(key=lambda x: (not os.path.isdir(os.path.join(current_path, x)), x.lower()))
            except PermissionError:
                return

            # 创建当前层级的所有节点
            # 注意：这里我们先全部创建出来，不预设父子级联关系，
            # 而是创建完子节点后，利用 bubble_up 自动计算父节点状态，这样最准确。
            
            my_children_ids = []

            for item in items:
                if item == OUTPUT_FILE or item == os.path.basename(__file__): continue
                
                full_path = os.path.join(current_path, item)
                is_dir = os.path.isdir(full_path)
                
                # 默认状态：根据忽略规则判断
                # 如果是文件，且被忽略 -> UNCHECKED，否则 -> CHECKED
                # 如果是文件夹，暂时设为 UNCHECKED，稍后会被子节点更新
                if is_dir:
                    initial_state = STATE_UNCHECKED 
                else:
                    is_ignored = self.processor.is_ignored_default(full_path, False)
                    initial_state = STATE_UNCHECKED if is_ignored else STATE_CHECKED

                display_text = f"{self.icons[initial_state]}{self.folder_icon if is_dir else self.file_icon}{item}"
                
                node_id = self.tree.insert(parent_node, "end", text=display_text, open=False)
                
                self.nodes[node_id] = {
                    "path": full_path,
                    "state": initial_state,
                    "is_dir": is_dir
                }
                
                my_children_ids.append(node_id)

                if is_dir:
                    add_node(node_id, full_path)
            
            # 本层节点加载完毕后，根据子节点状态计算当前文件夹的状态
            if parent_node != "":
                self.update_node_from_children(parent_node)

        # 开始递归加载
        add_node("", self.root_dir)

    def update_node_from_children(self, node_id):
        """根据子节点状态更新当前节点（仅计算逻辑，不递归）"""
        children = self.tree.get_children(node_id)
        if not children: return

        has_checked = False
        has_unchecked = False
        has_partial = False

        for child in children:
            s = self.nodes[child]["state"]
            if s == STATE_CHECKED: has_checked = True
            elif s == STATE_UNCHECKED: has_unchecked = True
            elif s == STATE_PARTIAL: has_partial = True

        new_state = STATE_UNCHECKED
        if has_partial:
            new_state = STATE_PARTIAL
        elif has_checked and has_unchecked:
            new_state = STATE_PARTIAL
        elif has_checked:
            new_state = STATE_CHECKED
        else:
            new_state = STATE_UNCHECKED
        
        self.set_node_visual(node_id, new_state)

    def set_node_visual(self, node_id, state):
        """更新数据和UI显示"""
        self.nodes[node_id]["state"] = state
        old_text = self.tree.item(node_id, "text")
        # 替换前4个字符 ([x] )
        new_text = self.icons[state] + old_text[4:]
        self.tree.item(node_id, text=new_text)

    def toggle_check(self, item_id):
        """处理点击切换"""
        node = self.nodes.get(item_id)
        if not node: return

        current_state = node["state"]
        
        # 状态机逻辑
        # 未选 -> 全选
        # 全选 -> 未选
        # 半选 -> 全选 (用户通常想把剩下的也选上)
        next_state = STATE_CHECKED if current_state != STATE_CHECKED else STATE_UNCHECKED
        
        # 1. 更新自己
        self.set_node_visual(item_id, next_state)

        # 2. 向下级联 (Cascade Down): 如果是文件夹，强制覆盖所有子孙
        if node["is_dir"]:
            self.cascade_down(item_id, next_state)

        # 3. 向上冒泡 (Bubble Up): 更新所有祖先的状态
        self.bubble_up(item_id)

    def cascade_down(self, parent_id, state):
        for child_id in self.tree.get_children(parent_id):
            self.set_node_visual(child_id, state)
            if self.nodes[child_id]["is_dir"]:
                self.cascade_down(child_id, state)

    def bubble_up(self, node_id):
        parent_id = self.tree.parent(node_id)
        if not parent_id: return

        # 记录旧状态，如果计算后状态没变，就不用继续往上递归了，节省性能
        old_parent_state = self.nodes[parent_id]["state"]
        
        self.update_node_from_children(parent_id)
        
        new_parent_state = self.nodes[parent_id]["state"]
        
        if new_parent_state != old_parent_state:
            self.bubble_up(parent_id)

    def on_click(self, event):
        item_id = self.tree.identify_row(event.y)
        if not item_id: return
        element = self.tree.identify_element(event.x, event.y)
        if element == "text":
            self.toggle_check(item_id)

    def generate(self):
        selected_files = set()
        for item_id, data in self.nodes.items():
            # 只有全选状态的文件才被包含
            # 半选的文件夹本身不包含，但其内部全选的文件会被遍历到
            if data["state"] == STATE_CHECKED and not data["is_dir"]:
                selected_files.add(data["path"])
        
        if not selected_files:
            messagebox.showwarning("Warning", "No files selected!")
            return

        self.processor.selected_paths = selected_files
        success, info, path = self.processor.generate_markdown(use_selection=True)
        self.root.destroy()
        
        if success:
            print(f"\n[SUCCESS] Generated context from {info} files.")
            print(f"File saved to: {path}")
        else:
            print(f"\n[ERROR] Failed: {info}")

    def run(self):
        self.root.mainloop()

# ================= 主程序入口 =================

def main():
    root_dir = os.getcwd()
    processor = FileProcessor(root_dir)

    print("="*60)
    print(f" Context Generator | Current: {root_dir}")
    print("="*60)
    print("1. [Full Mode]   Automatic (Default rules)")
    print("2. [Detail Mode] Select files via UI (Tri-state)")
    print("q. Quit")
    print("-" * 60)

    choice = input("Enter choice (1/2/q): ").strip().lower()

    if choice == '1':
        print("\nProcessing in Full Mode...")
        success, count, path = processor.generate_markdown(use_selection=False)
        if success:
            print(f"\n[SUCCESS] Merged {count} files into '{OUTPUT_FILE}'.")
        else:
            print(f"\n[ERROR] {count}")
    elif choice == '2':
        print("\nLaunching UI...")
        app = SelectionUI(root_dir, processor)
        app.run()
    elif choice == 'q':
        sys.exit()
    else:
        print("Invalid choice.")

if __name__ == "__main__":
    main()