# Sajha Yatra

Hackathon UDAAN · ST04

If you're travelling from one town to another in Nepal and have an hour to spare, where could you stop along the way?

We want to help travellers find nearby communities, see what people make or grow there, and plan stops around their interests and time. We'd also like local sellers to be able to put orders together so a traveller can pick everything up at one stop.

## Where we're starting

We've only set up the folders so far. Our first goal is to pick one route and show a few places worth stopping at. After that we'll work on trip planning, local listings and pickup.

## Stack

```mermaid
flowchart LR
    A[React + Tailwind CSS] <--> B[Flask] <--> C[(SQLite)]
```

The React code will go in [frontend/src](frontend/src/) and the Flask API in [backend/app](backend/app/). We'll keep local datasets in `data/` and out of Git.

[Research sources](research/sources.md) · [To-do list](docs/roadmap.md) · [Demo materials](presentation/)

**Team** — Pradeep Pant, Riya Joshi, and Bikash Tharu

[MIT License](LICENSE)
