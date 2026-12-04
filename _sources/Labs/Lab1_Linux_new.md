# 🔬 Lab1: Linux

## 📌 Objectives
- Students should be able to use commands like `ls`, `pwd`, and `cd` to explore directories, navigate using relative and absolute paths, and understand the structure of the Linux filesystem.
- Students should be able to create, copy, move and delete files and directories with `touch`, `mkdir`, `cp`, `mv`, `rm` and `rmdir`, including hidden and non-empty directories.
- Students should be able to use Tab and double-Tab completion, and the arrow keys with history search (configured in `~/.inputrc`), to type commands quickly and accurately.
- Students should be able to read and search text with `cat`, `head`, `tail`, `less`, `grep` and `find`, and to combine commands with output redirection (`>`) and pipes (`|`).
- Students should be able to inspect and set environment variables, edit `~/.bashrc`, and use `source`, `export` and `alias`.
- Students should be able to make a script executable with `chmod`, run it, and stop or kill running processes.
- Students should be able to extract archives, install software with `apt` and `pip`, and use `ssh`, `ping`, `ip` and basic `git` commands.

## Linux Commands 🐧
During class, we covered several basic Linux commands. In this lab, we will get hands-on practice with those commands.

1. To log in the Master computer, use your login ID, starting with `a27-`. 
1. Click the Terminal icon on the Dock to open a terminal and practice commands.

    ```{image} ./figures/Lab1_Terminal.png
    :width: 300
    :align: center
    ```
    <br>

1. You can select an open terminal and use `Ctrl + Shift + n` to open a new terminal window or `Ctrl + Shift + t` to add a new tab to the current terminal.

1. When observing the terminal (or Shell) you will notice the following
    - Syntax: `username@hostname:`(e.g., on the master: `a27-yy@masterX:`, on the robot: `pi@robotX`)
    - Current working directory: Represented as `~`, which refers to the user's home directory. 
    - Prompt: The `$` character followed by a blinking cursor, which indicates the terminal is active and ready for commands.

### Using Filesystem

To master Linux, it's crucial to understand the filesystem and become comfortable with the Terminal (or shell). While the command line may feel intimidating at first, regular practice will make it second nature.


1. **View Directory Contents**: Enter `ls` to see the contents of the current directory. You'll see directories like Desktop, Documents, and Downloads. Color coding helps identify types: directories are blue, files are white, executable files are bright green, and archived files are red. For now, just note that directories are blue and files are white.

1. **Display Current Directory Path**: Enter `pwd` to display the path of the current directory. This will show your home directory path, such as `/home/students/a27-m0`.

1. **Change Directory**: To move from your home directory to the Downloads directory, enter `cd Downloads`. The `cd` command stands for "change directory." Enter `ls` again to view the files inside the Downloads directory.

1. **Navigate to Parent Directory**: Use `cd ..` to navigate back to the home directory. In Linux, two dots `..` refer to the directory above (the parent directory). A single dot `.` refers to the current directory. While you don't use `cd .` to switch to the current directory, knowing this can be useful for some commands.

1. **Root Directory**: The root directory is always `/`. Enter `ls /` to list the contents of the root directory, and `cd /` to switch to the root directory. It's important to understand the difference between `ls Downloads` and `ls /Downloads`. The first command lists the contents of the Downloads directory within the current directory, while the second tries to list a Downloads directory directly under the root, which usually doesn't exist.

1. **View Root Directory Contents**: Enter `cd /` followed by `ls` to view the files inside the root directory.

1. **Return to Home Directory**: Enter `cd` to move back to your home directory. Note that `cd` is equivalent to `cd ~`.

1. **Complex Paths**: The `ls` and `cd` commands can also be used with more complex paths. For example, enter `ls /opt/ros/jazzy` to view the contents of the "jazzy" directory inside "ros," which is inside "opt." Switch to this directory using `cd /opt/ros/jazzy`. To move back up three parent directories, use `cd ../../..`.

1. **Autocomplete**: Type `cd /o` followed by the tab key. It will autocomplete to `cd /opt/`. Press the tab key again to see options like `google` and `ros`. Type `r` and press the tab key to choose `ros`, then press the tab key again to choose `jazzy` as it is the only directory inside `ros`. (See *Working Faster* below for double-Tab and the arrow keys.)

    ```{image} ./figures/Lab1_Autocomplete.gif
    :width: 520
    :align: center
    ```
    <br>

### Listing Files

Using the desktop GUI to list and move files is easier than using the Terminal and keyboard, but it's an important skill that you’ll appreciate as you advance with ROS and Linux.

1. **Basic Listing**: We've already looked at `ls`, which lists the files in the working directory. You're more likely to use a command like `ls -lah`. The bit after the command (the `-lah`) is known as the argument. This option modifies the behavior of the command. The `-l` argument lists files and directories in "long" format. Each file and directory is now on a single line, and before each file is a lot of text. First, you'll see letters and dashes, like `drwxr-xr-x`. These are `permissions`, and we briefly discussed in class.

    ```{image} ./figures/Lab1_ls-lah.png
    :width: 520
    :align: center
    ```
    <br>

1. **File Count**: After the permission letters, there's a single number. This is the number of files in the item. If it's a file, it will be 1, but if it's a directory, it will be at least 2. Each directory contains two hidden files: one with a single dot (`.`) and one with two dots (`..`). Directories containing files or other directories will have a higher number.

1. **Owner and Group**: Next, you'll see your username twice on each line. The first is the owner of the file, and the second is the group. Typically, these will be the same, and you'll see either `root` or your username. You can enter `ls -l /` to view the files and directories in the root directory that belongs to the root account.

1. **File Size**: The next number relates to the size of the files, in bytes. The `h` argument in `ls -lah` humanizes the number, making it easier to read.

1. **Hidden Files**: Be aware that hidden files in Linux are listed using the `-a` argument. Hidden files and directories begin with a dot (`.`), so you should never start a file or directory with a dot, unless you want to hide it. Typically, you can combine all three arguments into the command `ls -lah`.

### Creating and Deleting Files

Creating and deleting files is a fundamental computing skill. When using the Linux Terminal, remember that deleted files are not sent to the system recycle bin, so extra care is needed.

1. **Create a File**: Enter `cd` to move to the home directory. Type `touch testfile` and `ls -l` to view the files. You'll see a new file called `testfile` with a size of 0 because it's empty.

1. **Case Sensitivity**: Linux is case sensitive. If you enter `touch Testfile` (with a capital T), it creates a second file called `Testfile`. Enter `ls -l` to see both files. To avoid confusion, most people use lowercase letters consistently.

1. **Update Timestamp**: Enter `ls -l` and note the timestamp of `testfile`. Then enter `touch testfile` followed by `ls -l` and notice the updated time. The touch command updates files or directories with the current system time.

1. **No Spaces in File Names**: Avoid using spaces in file names. Entering `touch test file` creates two files: `test` and `file`. Instead, use an underscore (`_`), like `touch test_file`.

1. **Delete Files**: If you've followed the steps, you should have five files: `testfile`, `Testfile`, `test`, `file`, and `test_file`. To delete files, use the `rm` command. Enter `rm Testfile` to delete the file named `Testfile`. Enter `ls -l` to confirm its deletion.

1. **Use Wildcards**: Enter `ls test*` to view files that match the word `test` followed by any characters. The `*` wildcard means "any characters here." Enter `rm test*` to delete `test`, `testfile`, and `test_file`. Finally, enter `rm file` to delete it.

### Creating and Removing Directories

After learning to create files, you’ll want to know how to make directories and move items around.

1. **Create a Directory**: Enter `ls` to view directories in the home directory. Use `mkdir` to create directories. Enter `mkdir testdir` and `ls` again to see it.

1. **Timestamp Update**: Unlike touch, `mkdir` does not update the timestamp if used on an existing directory.

1. **Multiple Directories**: You can create multiple directories at once with `mkdir`. Enter `mkdir testdir2 testdir3` and `ls` to see several directories.

1. **Nested Directories**: You can create directories within directories using the directory path. Enter `mkdir Documents/photos` to create a `photos` directory inside `Documents`. The parent directory must exist, so `mkdir articles/reports` will fail if `articles` does not exist.

1. **Create Directory Path**: Use the `-p` option with `mkdir` to create a directory path. Enter `mkdir -p articles/reports` and `ls` to view the `articles` directory, and `ls articles` to see the `reports` directory inside.

1. **Remove a Directory**: Ensure you're in the home directory by entering `cd`. Then enter `ls` to view contents. Use `rmdir` to delete directories. Enter `rmdir testdir3` and `ls` to confirm deletion.

1. **Non-Empty Directories**: Try to delete the `articles` directory containing the `reports` directory. Enter `rmdir articles`. You will get an error. The `rmdir` command only removes empty directories. To delete non-empty directories, use `rm` with the `-r` (recursive) option. Enter `rm -r articles` to delete the `articles` directory containing the `reports` directory.

1. **Interactive Deletion**: Use the `-i` (interactive) option with `rm` to prompt before each deletion. Enter `rm -ri test*` and enter `Y` or `y` for each prompt. Using `-i` is a good practice with the `rm` command.


### Copying, Moving, and Renaming Files

In Linux, renaming a file is essentially moving it from one name to another, and copying a file involves moving it without deleting the original.

1. **Create Test File and Directory**: Enter `touch testfile` and `mkdir testdir` to create a test file and directory in your home directory. Enter `ls` to confirm their presence.

1. **Move Files and Directories**: Use the `mv` command with two arguments: source and destination. Enter `mv testfile testdir` to move `testfile` into `testdir`. Enter `ls` to see it’s no longer in the home directory, and `ls testdir` to see it inside `testdir`. Create a new directory with `mkdir newparent`.

1. **Move Directories**: Move directories with files using the same command. Enter `mv testdir newparent` to move `testdir` into `newparent`. Enter `cd newparent/testdir` and `ls` to see `testfile` inside `testdir`.

1. **Move Up Levels**: Use the double dot (`..`) to move up directories. Enter `ls -la` to view files, including single and double dot entries. Move `testfile` up one level with `mv testfile ..` and enter `cd ..` to move to the parent directory.

    ```{hint}
    Use the tab key to autocomplete paths for the following step.
    ```

1. **Longer Paths**: Move files using longer paths. Enter `cd ~` to return to the home directory, then `mv newparent/testfile newparent/testdir/testfile` to move `testfile` back to `testdir`. Enter `ls newparent/testdir` to confirm.

1. **Rename Files**: Rename and move a file at the same time. Enter `mv newparent/testdir/testfile newparent/testfile2`. Enter `ls newparent` to see `testfile2` in the `newparent` directory.

### Useful Commands

Linux is a vast and versatile command line language with hundreds of commands you can learn. Here are a few that can help you get more from your Ubuntu.

1. **View Processor Details**: Enter `cat /proc/cpuinfo` to see details about the processors.

1. **Using `cat`**: The `cat` command lists the contents of a text file, such as `cpuinfo`. You can also open this text file using gedit, a GUI text editor. Enter `gedit /proc/cpuinfo` to view the file in gedit. Note that `cpuinfo` is read-only.

1. **View Memory Information**: Enter `cat /proc/meminfo` to get information about your memory.

1. **Process Status**: Type `ps` to see two items: `bash` and `ps`. To view processes used by other users (including those started by root), enter `ps -a`. This option shows processes for all users but does not include background processes. For that, enter `ps -A` or `ps -e`, which shows every process on the system, including background processes. You may need to pipe it through `less` using `ps -e | less`. The `less` command allows you to view the contents one screen at a time. Press `q` to exit `less`.

1. **Real-Time Process Monitoring**: While `ps` is useful, you may need to view processes in real-time, especially to check CPU and memory usage. Use the `top` command for this.

1. **Shutdown and Restart**: To shut down the computer from the command line, enter `sudo shutdown -h now`. The `-h` option stands for "halt." To restart, enter `sudo shutdown -r` or `sudo reboot`.

### Input, Output, and Pipes

1. **Redirect Output**: Change the standard output using the `>` character after your command. For example, `ls -l /etc` lists all items in the `/etc` directory. Using `ls -l /etc > etc.txt` outputs the list to a new text file called `etc.txt`.

1. **View Output File**: The `etc.txt` file now contains the output from the `ls` command. Check it using `cat etc.txt` or `nano etc.txt`. The output from `ls -l` was sent to this file instead of the screen. Press `Ctrl+X` to quit `nano`. The `>` character allows you to output to files, but you can also get input from a file.

1. **Using Pipes**: As you advance in Linux, you create more powerful commands using the pipe character (`|`). Enter `cat ~/.bashrc` to display the `.bashrc` file's content. Now enter `cat ~/.bashrc | wc`. The output from `cat` is piped into the `wc` (word count) command, showing the number of lines, words, and characters in the document.

1. **Chaining Commands**: You can pipe commands multiple times. Enter `cat ~/.bashrc | sort | grep source*` to list lines starting with "source" in alphabetical order. The output from `cat` is passed to `sort`, and `sort`'s output is passed to `grep`, which filters out content starting with "source."


### Working Faster: Tab, Double Tab and the Arrow Keys

You will type hundreds of commands in this course. These three habits will save you more time than any other skill in this lab.

#### Tab completion

1. **Single Tab completes what is unambiguous.** Type `cd ~/Doc` and press **Tab**. It completes to `cd ~/Documents/`. If you type `cd ~/Do` instead, there are two candidates (`Documents` and `Downloads`), so Tab does nothing but beep.

1. **Double Tab lists the candidates.** With `cd ~/Do` still on the line, press **Tab twice** quickly. The shell prints `Documents/  Downloads/`. Type one more letter (`w`) and press Tab: it completes to `Downloads/`.

1. **Tab completes more than file names.** Try each of these, pressing Tab (or Tab Tab) where you see `<Tab>`:
    - Commands: `gedi<Tab>` becomes `gedit`. `sys<Tab><Tab>` lists every command that starts with `sys`.
    - Variables: `echo $ROS_<Tab><Tab>` lists the `ROS_*` variables.
    - ROS 2 (once ROS is sourced, which Lab 2 sets up): `ros2 <Tab><Tab>` lists the sub-commands, `ros2 topic <Tab><Tab>` lists the topic commands, and `ros2 run turtlesim <Tab><Tab>` lists the programs in that package.
    - Build tools: `colcon bui<Tab>` completes `build`. Later in the course, `ccbuild --packages-select lab<Tab>` completes your package names.

    ```{tip}
    If completing is slow, you are typing too much. If it does not complete, either the text is ambiguous (press Tab Tab to see why) or the thing does not exist (you misspelled something earlier in the path).
    ```

#### The arrow keys and command history

1. **Up and Down** walk through the commands you typed before. Press **↑** a few times, then **↓** to come back.

1. **Search by prefix.** On the course computers the arrow keys do something smarter: type `ls` and **do not press Enter**. Now press **↑**. It shows only previous commands that *start with* `ls`. Press **↓** to go forward again. Compare with an empty prompt, where ↑ shows every previous command.

1. **Where does that come from? The `~/.inputrc` file.** Bash reads its keyboard behavior from a library called *readline*, which is configured by `~/.inputrc`. Look at yours:

    ```bash
    cat ~/.inputrc
    ```

    You should see (the instructor maintains this file for you):

    ```bash
    # ~/.inputrc: readline initialization file.
    $include /etc/inputrc

    # Arrow keys search history based on what's already typed
    "\e[A": history-search-backward
    "\e[B": history-search-forward

    # Case-insensitive tab completion
    set completion-ignore-case on
    ```

    - `$include /etc/inputrc` keeps all of Ubuntu's defaults. A user `~/.inputrc` *replaces* the system file, it does not add to it, so this line must stay.
    - `"\e[A"` is the code your terminal sends for the Up arrow, `"\e[B"` is Down. We bind them to *search backward/forward in the history for lines that start with what I have typed*.
    - `set completion-ignore-case on` makes Tab ignore capitals. Try `cd ~/dow<Tab>`: it completes to `Downloads/` even though you typed a lowercase `d`.

1. **Try it yourself (and then put it back).**
    1. Open the file: `nano ~/.inputrc`.
    1. Put a `#` in front of the two arrow-key lines, save (`Ctrl+O`, Enter) and exit (`Ctrl+X`).
    1. Open a **new** terminal window. Readline reads `.inputrc` only when a shell starts, so `source ~/.bashrc` will not help.
    1. Type `ls` and press ↑. Now it shows the previous command, whatever it was.
    1. Remove the `#` characters, open another new terminal, and confirm the prefix search works again.

    ```{note}
    The `.inputrc` file may be overwritten by the instructor's sync. If your edits disappear, that is expected. Do not store anything else in it.
    ```

#### Other keyboard shortcuts worth knowing

| Keys | What it does |
|---|---|
| `Ctrl+C` | Stop the running program (you will use this to stop every ROS node) |
| `Ctrl+D` | End of input: exits the shell (same as `exit`) |
| `Ctrl+L` | Clear the screen (same as `clear`) |
| `Ctrl+A` / `Ctrl+E` | Jump to the start / end of the line |
| `Ctrl+U` / `Ctrl+W` | Delete to the start of the line / delete the previous word |
| `Ctrl+R` | Search history for any text anywhere in a command; press `Ctrl+R` again for the next match, Enter to run, `Esc` to edit |
| `Ctrl+Shift+C` / `Ctrl+Shift+V` | Copy / paste in the terminal (plain `Ctrl+C` interrupts!) |
| `!!` | Repeat the previous command (e.g., `sudo !!` re-runs it as root) |

Run `history | tail` to see your last commands and `history | grep ros2` to find old ones.

### Getting Help

1. **`--help`**: most commands print a short summary of their options. Try `ls --help | less` and `mkdir --help`. For ROS: `ros2 topic --help` and `ros2 topic echo --help`.
1. **`man`** shows the full manual page: `man ls`. Use the arrow keys or Space to scroll, `/word` to search, and `q` to quit.
1. **`which`** tells you which file runs when you type a command: `which python3`, `which ros2`. If `which ros2` prints nothing, ROS is not sourced in this terminal.

### Reading and Searching Text

1. **Look at the beginning or the end of a file.** `head` prints the first 10 lines, `tail` the last 10. Try `head -n 3 /proc/cpuinfo` and `tail -n 5 ~/.bashrc`. `tail -f file` keeps printing new lines as they are added, which is useful for logs.
1. **Page through long output with `less`.** Try `less /etc/passwd`. Space moves down a page, `/text` searches, `q` quits. `cat file | less` and `command | less` do the same for any output.
1. **Search inside files with `grep`.** `grep source ~/.bashrc` shows every line containing `source`. Useful options: `-i` ignores case, `-n` shows line numbers, `-r` searches a whole directory (`grep -rn "cmd_vel" ~/master_ws/src`), and `-v` shows lines that do *not* match. Pipes combine it with anything: `ros2 topic list | grep scan`.
1. **Find files by name with `find`.** `find ~ -name "*.py"` lists every Python file under your home directory. `find ~/master_ws/src -name "setup.py"` helps when you lose a package.
1. **Count things with `wc`.** `ls | wc -l` counts the entries in a directory.

### Environment Variables, `.bashrc` and Aliases

Your robot software finds its settings in *environment variables*: named values the shell passes to every program it starts.

1. **Print a variable.** `echo $HOME` and `echo $USER`. A `$` in front of a name means "the value of".
1. **List them all, or filter.** `env | sort | less`. After ROS is set up (Lab 2): `env | grep ROS` shows `ROS_DOMAIN_ID`, `ROS_DISTRO` and others.
1. **Set one for this terminal only.** `export MY_NAME=cadet`, then `echo $MY_NAME`. Open a new terminal and run `echo $MY_NAME`: it is empty. An exported variable lives only in that shell and the programs it starts.
1. **Make settings permanent with `~/.bashrc`.** Bash runs `~/.bashrc` every time a terminal opens. This is where ROS and your `ROS_DOMAIN_ID` are set. Open it with `gedit ~/.bashrc` (or `nano ~/.bashrc`) and scroll to the bottom to see what the course put there.
1. **`source` runs a file in your current shell.** After editing `.bashrc` you do not need a new terminal: `source ~/.bashrc` applies the changes now. (The `.inputrc` is the exception, as noted above.) You will also use `source install/setup.bash` after building a ROS workspace.
1. **Shortcuts with `alias`.** Type `alias ll='ls -lah'` and then `ll`. Add the line to `.bashrc` to keep it. Run `alias` with no arguments to list all your aliases. In Lab 6 you will meet `ccbuild`, a function that does a build in the right directory, and in Lab 7 an alias that starts the robot over SSH.
1. **`PATH`** is the list of directories searched for commands: `echo $PATH | tr ':' '\n'`. This is why `ls` works from anywhere but your own script needs `./` in front.

### Running Your Own Programs

1. **Create a small script:**
    ```bash
    nano hello.py
    ```
    Type the following, then save and exit:
    ```python
    #!/usr/bin/env python3
    print("Hello from Linux")
    ```
    The first line (the *shebang*) tells Linux which program should run the file.

1. **Run it through the interpreter:** `python3 hello.py`.

1. **Run it as a program.** Try `./hello.py`. You get *Permission denied* because the file is not executable yet. Check `ls -l hello.py`: there is no `x` in the permission string.

1. **Make it executable:** `chmod +x hello.py`, then `ls -l hello.py` (the `x` is there and the name is green) and `./hello.py`. The `./` means "in the current directory", which is not in `PATH`.

    ```{note}
    `chmod +x` makes the file executable for everyone. To make it executable **only for the owner**, use `chmod u+x`. Permissions are written as three groups, owner / group / others, and each can be `r` (read), `w` (write) and `x` (execute). You will be asked about this later.
    ```

1. **Stop a running program** with `Ctrl+C`. If a program ignores it (or runs in another terminal), find it with `ps -e | grep python` and stop it with `kill <pid>`, or by name with `pkill -f hello`. Use `kill -9 <pid>` only as a last resort.

### Archives and Downloads

Many files in this course arrive as `.tar.xz`, `.tar.gz` or `.zip`.

1. **Extract a tar archive:** `tar -xf archive.tar.xz` (**x** = extract, **f** = file name). Add `-v` to list what it extracts. To see the content without extracting: `tar -tf archive.tar.xz`.
1. **Create one:** `tar -czf backup.tar.gz mydir/` (**c** = create, **z** = gzip compress).
1. **Zip files:** `unzip risk.zip` extracts, and `unzip -l risk.zip` lists.
1. **Download from a terminal:** `wget https://example.com/file.zip` (if the tool is installed), or use the browser and look in `~/Downloads`.
1. **Check free disk space:** `df -h` (the whole disk) and `du -sh ~/Downloads` (one directory).

### Editors

| Tool | Command | When to use |
|---|---|---|
| `nano` | `nano file` | Quick edits in a terminal, including over SSH. `Ctrl+O` saves, `Ctrl+X` exits. |
| `gedit` | `gedit file` | Simple graphical editor on the master computer. |
| VS Code | `code .` | Opens the current directory as a project. Use it for all your Python code. |

Always run `code .` from the directory you want as the project root, for example `cd ~/master_ws/src/ece387-yourname && code .`.

### Software: `sudo`, `apt` and `pip`

1. **`sudo`** runs one command with administrator rights (you will use it for `apt`, `shutdown` and on your robot). Read the command twice before you press Enter: with `sudo` the system will not stop you from deleting files it needs.
1. **`apt`** installs system software on Ubuntu: `sudo apt update` refreshes the package list, `sudo apt install ros-jazzy-usb-cam` installs a package, and `apt list --installed | grep rqt` shows what is installed. ROS packages are named `ros-<distro>-<package-name>`, with dashes instead of underscores.
1. **`pip`** installs Python libraries: `pip install scikit-learn`. Use `python3 -c "import numpy; print(numpy.__version__)"` to check that a library is available.

### Network Basics

You will use these in Lab 5 to find and log in to your robot.

1. **`hostname`** prints this computer's name. **`ip a`** (short for `ip address`) lists the network interfaces and their addresses, such as `192.168.50.x` on the robot's Wi-Fi.
1. **`ping robotX`** (or an IP address) tests whether another computer answers. Stop it with `Ctrl+C`. `ping -c 3 192.168.50.1` sends exactly three.
1. **`ssh pi@robotX`** opens a terminal on the robot, and `exit` (or `Ctrl+D`) closes it. The prompt shows which computer you are on: `a27-yy@masterX` or `pi@robotX`. Check it before you run anything. `scp file pi@robotX:~/` copies a file to the robot.
1. **`date`** shows the date and time. Computers in a ROS network must agree on the time, and you will compare the robot's `date` with the master's in Lab 9.

### Git Basics

You will submit all your code with Git. After you follow [Git Repo Setup](../Appendix/GitSetup.md):

```bash
git status                    # What changed?
git add -A                    # Stage everything
git commit -m "Lab1 done"     # Save a snapshot with a message
git push                      # Upload to GitHub
git pull                      # Download changes from GitHub
git log --oneline | head      # Last few commits
```

Read the output of `git status` before you commit and before you push. It tells you which files will be included.

### A Short Challenge

Use only the keyboard (and as few keystrokes as possible, thanks to Tab and the arrow keys) to do the following in your home directory. Write down which shortcut you used for each step.

1. Create a directory `lab1_challenge` and go into it.
1. Copy `~/.bashrc` into it as `bashrc_copy`.
1. Create a file `sources.txt` that contains only the lines of `bashrc_copy` that mention `source`, in alphabetical order. (Hint: `grep`, `sort` and `>`.)
1. Display how many lines `sources.txt` has.
1. Show the five most recent commands that contain `grep` from your history.
1. Clean up: leave the directory and remove it with `rm -ri lab1_challenge`.


## 🚚 Deliverables

1. Visit [Git Repo Setup](../Appendix/GitSetup.md) to create a ROS workspace on the `Master` computer and configure your ECE387 classroom repository.
1. Submit Lab 1 on Gradescope.

<br>

**References**
<br>
1. "Raspberry Pi Tips, Tricks & Fixes Vol. 35", Edited by James Cale, BDM Limited, 2019, ISBN: 2046-2743.
