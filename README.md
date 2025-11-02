# AutoLevel Architect

A Pygame dungeon crawler where each level is procedurally generated and verified by an AI agent. The AI ensures every level is a solvable, non-linear puzzle with a meaningful lock-and-key progression.

## Features

- **AI-Powered Level Generation:** No two levels are the same. The AI designs a new challenge every time.
- **Guaranteed Solvable Puzzles:** The AI Evaluator ensures that every generated level has a valid solution path.
- **Dynamic Difficulty:** Choose from Easy, Medium, or Hard. The AI adjusts the maze size, complexity, and puzzle logic to match.
- **Meaningful Progression:** The AI generator is designed to create non-linear challenges, placing the key and exit in separate maze branches to encourage exploration.
- **Playable Interface:** A clean Pygame interface with fog-of-war mechanics to make exploration challenging.
- **Containerized:** Includes a Dockerfile for easy, one-command setup and evaluation, ensuring it runs anywhere.

[Watch the video demo here](https://drive.google.com/file/d/1hDzd_fh_Vql6edugRK7HtATU_FgF4WBf/view?usp=sharing)

## Getting Started

### Prerequisites

- Python 3.11+
- Pygame 2.6.1

### Local Setup

1.  **Clone the repository:**
    ```sh
    git clone <your-repo-url>
    cd <your-repo-directory>
    ```

2.  **Install dependencies:**
    ```sh
    pip install -r requirements.txt
    ```

3.  **Run the game:**
    ```sh
    python main.py
    ```
    You will be prompted to choose a difficulty and number of levels.

---

### Running with Docker

**Prerequisites:**
- You must have Docker installed on your system.

**1. Build the Docker Image**

Open your terminal in the project's root directory and run:
```sh
docker build -t autolevel-architect .
```

**2. Run the Docker Container**

Running a Pygame GUI application inside Docker requires connecting the container to your host's display.

**On Linux:**

First, allow local connections to your X server:
```sh
xhost +local:docker
```
Then, run the container:
```sh
docker run -it --rm -e DISPLAY=$DISPLAY -v /tmp/.X11-unix:/tmp/.X11-unix autolevel-architect
```

**On Windows:**

1.  Install and run an X server like [VcXsrv](https://sourceforge.net/projects/vcxsrv/).
2.  When configuring VcXsrv, make sure to check "Disable access control".
3.  Find your computer's local IP address (run `ipconfig` in Command Prompt).
4.  Run the container, replacing `YOUR_IP_ADDRESS` with your actual local IP:
    ```sh
    docker run -it --rm -e DISPLAY=YOUR_IP_ADDRESS:0.0 autolevel-architect
    ```

**On macOS:**

1.  Install and run [XQuartz](https://www.xquartz.org/).
2.  In XQuartz preferences, go to the "Security" tab and enable "Allow connections from network clients".
3.  Find your local IP address (e.g., `ifconfig | grep "inet "`).
4.  Run the container, replacing `YOUR_IP_ADDRESS` with your actual local IP:
    ```sh
    docker run -it --rm -e DISPLAY=YOUR_IP_ADDRESS:0 autolevel-architect
    ```
