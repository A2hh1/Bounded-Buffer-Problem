# Bounded Buffer Problem Simulation

This project demonstrates the **Bounded Buffer Problem** (also known as the **Producer–Consumer Problem**) using multiple implementations.

It was developed as an educational operating systems project to show how synchronization works when multiple producers and consumers access a shared buffer.

## Project Overview

The bounded buffer problem is a classic synchronization problem in operating systems. Producers generate items and place them into a shared buffer, while consumers remove items from that buffer. Proper synchronization is required to ensure that:

- producers do not insert items into a full buffer
- consumers do not remove items from an empty buffer
- shared data is accessed safely without race conditions

This repository contains three versions of the simulation.

## Files

### `bounded_buffer_cli.py`
A command-line Python implementation of the bounded buffer problem using:

- `threading`
- `Semaphore`
- `Lock`

This version focuses on the synchronization logic and prints producer/consumer activity in the terminal.

### `bounded_buffer_gui.py`
A graphical Python implementation using **Tkinter**.

This version provides a visual simulation of the producer–consumer process and allows the user to enter:
- buffer size
- number of producers
- number of consumers

### `bounded_buffer_web.html`
A browser-based visual simulation of the bounded buffer concept using HTML, CSS, and JavaScript.

This version is useful for demonstrating the behavior in a simple interactive way inside the browser.

## Technologies Used

- Python
- Tkinter
- HTML
- CSS
- JavaScript

## How to Run

### 1. Command-line Version
Make sure Python is installed, then run:
python bounded_buffer_cli.py

### 2. GUI Version
Run: 
python bounded_buffer_gui.py

### 3. Web Version
Open the HTML file directly in your browser:
bounded_buffer_web.html