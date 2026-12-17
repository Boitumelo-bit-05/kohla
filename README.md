# Kohla

Addresses and delivery tracking for places with no street address, starting in Lesotho.

Many homes and shops in Lesotho have no street address. Kohla gives every place a short code, a GPS pin, and landmark directions, so couriers can find it.

![Kohla deliveries](docs/screenshot.png)

## Features
- Register a place and get a Kohla code (e.g. `HIG-3661`)
- Look up a place by code or landmark words
- Create a delivery to a Kohla code and get a tracking ID
- Update delivery status: picked up, in transit, delivered
- Delivery is confirmed with a recipient PIN

## Run it locally
You need Python 3 only. No installs.

    git clone https://github.com/Boitumelo-bit-05/kohla.git
    cd kohla
    python3 server.py

Then open http://localhost:8000

## Roadmap
- Courier page with one-tap status buttons
- WhatsApp and SMS lookup
- Community verification of places
- Business dashboard
- Deployment on AWS with Docker and Terraform

## Tech
Python standard library, JSON storage, plain HTML/CSS/JavaScript.