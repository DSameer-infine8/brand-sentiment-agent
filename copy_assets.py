import os
import shutil

src_dir = r"C:\Users\ASUS\.gemini\antigravity-ide\brain\956a0cc2-57e8-4b7b-bafe-917b84f6d20a"
dest_dir = r"s:\AI_Agent\Agentic_pro\brand-sentiment-agent\assets"

os.makedirs(dest_dir, exist_ok=True)

shutil.copy(os.path.join(src_dir, "architecture_diagram_1783250850188.png"), os.path.join(dest_dir, "architecture_diagram.png"))
shutil.copy(os.path.join(src_dir, "cover_page_banner_1783250865754.png"), os.path.join(dest_dir, "cover_page_banner.png"))

print("Assets copied successfully to the assets folder!")
