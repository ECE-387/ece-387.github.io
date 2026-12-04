# ECE387
ECE387 Course Web

### How to install required Python packages? 
- Open a terminal.
- Navigate to the root folder and find requirements.txt
- run `pip install -r requirements.txt`
- I recommned using a virtual environment.

### How to build and publish?
- Run the following under the `book` folder.
- Build: `jupyter-book build --all .`  
- Publish: `ghp-import -n -p -f _build/html` 

### Updating the schedule
- `book/schedule.md` is auto-generated — edit `book/schedule.xlsx` instead.
- The `Schedule` sheet has columns `Lesson`, `Topic`, `Link`, `Due`. `Link` is
  the relative path for a Lab link (e.g. `Labs/Lab1_Linux.md`); leave it blank
  for a plain topic with no link.
- `schedule.md` regenerates automatically — every `jupyter-book build` runs
  `book/make_schedule.py` as a Sphinx extension (see `_config.yml`:
  `sphinx.local_extensions`) and stamps the "Last Updated" line with today's
  date. No manual step needed; just edit the Excel file and build.

### Recommended extensions for vscode
- Python, Python Extension Pack
- Jupyter, MyST-Markdown

### Convert jupyter notebook to markdown
- jupytext https://jupytext.readthedocs.io/en/latest/using-cli.html
- install: pip install jupytext
- How to use: jupytext lab2.ipynb --to md

### To remove version constraints

To remove version constraints from a requirements.txt file (e.g., turning numpy==1.23.4 into numpy), you can use a simple shell command or Python script.
```bash
sed -E 's/[<=>~!]=?.*//' requirements.txt > requirements_no_versions.txt
```