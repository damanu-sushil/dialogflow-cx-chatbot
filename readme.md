# Dialogflow CX Chatbot Webhook (Python)

## Getting Started

This is a Flask project for creating a webhook for a chatbot in the Dialogflow CX console.

## Prerequisites

To install the necessary software, ensure you have the following:

- **VS Code** (or any preferred IDE)
- **Python 3.x** (Download from [here](https://www.python.org/downloads/))
- **pip** (Python package manager)
- **Required Python packages:**
  ```sh
  pip install flask
  pip install requests
  pip install -r requirements.txt
  pip install virtualenv
  ```

## Installing

Follow these steps to set up the development environment:

### 1. Clone the Repository

```sh
 git clone https://github.com/sushil-credencesoft/chatbot-webhook.git
```

Make sure you have the necessary access to clone the repo.

### 2. Install Python

- Download and install Python from [here](https://www.python.org/downloads/).
- Set Python to your system variable so it can be accessed globally.
- Install an IDE (VS Code, PyCharm, etc.) from their official websites.

### 3. Set Up the Project

- Clone the repository and open it in **VS Code**.
- Set up a virtual environment using the Python pip manager:
  ```sh
  pip install virtualenv
  virtualenv MyVenv
  ```
- Activate the virtual environment:
  ```sh
  MyVenv\Scripts\activate  # For Windows
  source MyVenv/bin/activate  # For Mac/Linux
  ```

### 4. Install Dependencies

Run the following command to install required Python libraries:

```sh
pip install -r requirements.txt
```

### 5. Run the Webhook

Start the webhook by executing:

```sh
python webhook.py
```

### 6. Configure Dialogflow CX Webhook

- Go to the **Dialogflow CX Console**.
- Navigate to the **Webhook** section.
- Set up the required webhooks and integrate them with your chatbot.

Now, your webhook is ready to process requests from Dialogflow CX! 🚀

