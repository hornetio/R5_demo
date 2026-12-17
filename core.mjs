services:
  ollama:
    image: ollama/ollama:0.13.5
    volumes:
      - models:/root/.ollama
    environment:
      OLLAMA_NUM_PARALLEL: "1"
  lab:
    build: .
    depends_on:
      - ollama
    environment:
      MODEL: ${MODEL:-qwen2.5-coder:1.5b}
      OLLAMA_URL: http://ollama:11434
      BIND: 0.0.0.0
    ports:
      - "127.0.0.1:${LAB_PORT:-8787}:8787"
    read_only: true
    cap_drop: [ALL]
    security_opt:
      - no-new-privileges:true
    pids_limit: 80
    mem_limit: 512m
volumes:
  models:
