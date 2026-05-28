# Terminal Tool Issue Workaround

## Problem
The `terminal` tool in Hermes occasionally fails with:
```
TypeError: subprocess.Popen() got multiple values for keyword argument 'creationflags'
```
This prevents executing shell commands, file searches, reads, writes, etc.

## Workaround
Use `execute_code` with Python's built-in file and OS operations as a reliable alternative for file system tasks.

### Examples

**Listing directory contents:**
```python
import os
print(os.listdir(r'C:\path\to\directory'))
```

**Reading a file:**
```python
with open(r'C:\path\to\file.txt', 'r', encoding='utf-8') as f:
    content = f.read()
```

**Writing a file:**
```python
content = "# Hello World\n"
with open(r'C:\path\to\file.txt', 'w', encoding='utf-8') as f:
    f.write(content)
```

**Searching for files (using glob and os.walk):**
```python
import os
import glob

def find_files(pattern, root_dir):
    matches = []
    for root, dirnames, filenames in os.walk(root_dir):
        for filename in glob.glob(pattern, root_dir=root):
            matches.append(os.path.join(root, filename))
    return matches

# Example: find all .md files
md_files = find_files('*.md', r'C:\Users\ai9\Documents')
```

**Running a simple command (if needed):**
```python
import subprocess
result = subprocess.run(['echo', 'hello'], capture_output=True, text=True)
print(result.stdout)
```

## When to Use
- When `terminal` tool fails repeatedly with the creationflags error.
- For file system operations (read, write, search, list).
- For simple command execution where you don't need interactive shell features.

## Note
This workaround is not a full replacement for the terminal tool (which supports background processes, PTY, etc.), but it resolves the immediate blocking issue for file-related tasks.

---
*Documented from session where terminal tool failed and execute_code was used to write scraped data files.*