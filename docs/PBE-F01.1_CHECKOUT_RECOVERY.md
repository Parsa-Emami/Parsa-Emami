# PBE-F01.1 checkout recovery

Run 46600609903 failed in checkout because Git reported "No url found for submodule path 'Parsa-Emami' in .gitmodules". The root tree contained an orphan gitlink (mode 160000, commit 361abc40d9db145cab27df4fbc820534a08184fc), and no .gitmodules. Remove only the orphan tree entry; the prior commit preserves it and no nested repository contents or root source files are changed. The main profile README, assets, scripts, and site remain intact. Revalidate exact-head static, browser, capture and online checks.
