# VBox Smart Vending Management System

An educational internship project focused on web
development and UI/UX design.

## Project Overview

VBox Management System is a web-based prototype
designed for vending machine monitoring, inventory
management and technical maintenance.

## Planned Features

- User authentication
- Management dashboard
- Vending machine management
- Inventory tracking
- Sales analytics
- Maintenance requests
- Responsive user interface

## Technology Stack

- HTML5
- CSS3
- JavaScript
- Python
- Flask
- SQLite (planned)

## Installation

Create a virtual environment:

    python3 -m venv .venv

Activate the virtual environment:

    source .venv/bin/activate

Install dependencies:

    pip install -r requirements.txt

Run the application:

    python3 app.py

Open http://127.0.0.1:5000 in your browser.

## Project Status

Version 0.4 - SQLite database integration.

### Completed

- Flask project initialization
- Responsive management interface
- Sidebar navigation
- Mobile navigation
- User authentication
- Password hashing
- Session management
- CSRF protection
- Protected dashboard access
- Logout functionality
- SQLite database integration
- Relational database schema
- Database-based authentication
- Automatic database initialization

### Database Structure

The SQLite database contains six tables:

- users
- machines
- products
- inventory
- sales
- maintenance

The database is automatically initialized
when the application starts.

User passwords are stored as password hashes.

### Next Steps

- Dashboard statistics
- Vending machine management
- Inventory tracking
- Sales analytics
- Maintenance requests

### Project Environment

This project is a local educational prototype.
It is not connected to production vending
machines or real company databases.tration.es.