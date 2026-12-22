#!/usr/bin/env python3
"""伺服器端訊息繁中化：改寫伺服器 mods 資料夾內兩個 jar 的 en_US.lang（伺服器只讀 en_US）。
用法：patch_server_jars.py <伺服器 mods 資料夾> <輸出資料夾>   （原檔不會被修改，請自行備份後替換）
涵蓋：GTNewHorizonsCoreMod（歡迎訊息 9 條，對齊 2.9.0 位元碼佔位符）、YAMCore（魔法護盾 2 條）。"""
import glob
import os
import sys
import zipfile

T = {
    ('GTNewHorizonsCoreMod', 'assets/dreamcraft/lang/en_US.lang'): {
        'dreamcraft.welcome.welcome': '歡迎來到格雷科技：新視野 %s',
        'dreamcraft.welcome.guide': '看看指南有什麼新內容！綁定一個快捷鍵來使用它。',
        'dreamcraft.welcome.questbook': '任務書有快捷鍵，請檢查你的按鍵設定。',
        'dreamcraft.welcome.gtnh_wiki': 'GTNH 維基連結：%s',
        'dreamcraft.welcome.click_wiki': '點擊開啟維基！',
        'dreamcraft.welcome.report_bug': '請在 GitHub 上回報錯誤：',
        'dreamcraft.welcome.click_github': '點擊開啟 GitHub！',
        'dreamcraft.welcome.visitdiscord': '歡迎加入我們的 Discord：%s',
        'dreamcraft.welcome.click_discord': '點擊開啟 Discord！',
    },
    ('YAMCore', 'assets/yamcore/lang/en_US.lang'): {
        'yamcore.char.protection.give': '一道魔法護盾出現……',
        'yamcore.char.protection.remove': '你的魔法護盾消失了……',
    },
}


def apply(txt, tr):
    out = []
    hits = 0
    for line in txt.split('\n'):
        ending = '\r' if line.endswith('\r') else ''
        body = line[:-1] if ending else line
        if '=' in body:
            k = body.split('=', 1)[0]
            if k in tr:
                out.append(f'{k}={tr[k]}{ending}')
                hits += 1
                continue
        out.append(line)
    return '\n'.join(out), hits


def main():
    if len(sys.argv) != 3:
        raise SystemExit('用法：patch_server_jars.py <伺服器 mods 資料夾> <輸出資料夾>')
    mods, outdir = sys.argv[1:3]
    if not os.path.isdir(mods):
        raise SystemExit(f'ERROR: 找不到 mods 資料夾：{mods}')
    os.makedirs(outdir, exist_ok=True)
    if os.path.realpath(mods) == os.path.realpath(outdir):
        raise SystemExit('ERROR: 輸出資料夾不能和 mods 資料夾相同，否則原始 jar 會被覆寫損壞')
    for (prefix, entry), tr in T.items():
        matched = sorted(glob.glob(os.path.join(mods, prefix + '*.jar')))
        if not matched:
            print(f'WARNING: 找不到 {prefix}*.jar')
            continue
        for src in matched:
            dst = os.path.join(outdir, os.path.basename(src))
            hits = 0
            with zipfile.ZipFile(src) as zi, zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED) as zo:
                for it in zi.infolist():
                    d = zi.read(it.filename)
                    if it.filename == entry:
                        d_str, hits = apply(d.decode('utf-8'), tr)
                        d = d_str.encode('utf-8')
                    zo.writestr(it, d)
            print(f'patched {dst} ({hits}/{len(tr)} keys)')
            if 0 < hits < len(tr):
                print(f'WARNING: {os.path.basename(src)} 有 {len(tr) - hits} 條沒有命中，模組版本可能不同')
            if hits == 0:
                raise SystemExit(f'ERROR: {os.path.basename(src)} 沒有命中任何目標鍵，請檢查版本相容性')


if __name__ == '__main__':
    main()
