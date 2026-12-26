# Validation / Validação

## Python

Run / Execute `python -B -m unittest discover -s tests` from the repository root / na raiz do repositório.

## Home Assistant 2026.12.2

Run the following only in a disposable container with an empty /work directory. The fake remote records commands in memory. Never mount a real Home Assistant configuration.

Execute somente em um contêiner descartável com /work vazio. O controle simulado registra os comandos em memória. Nunca monte uma configuração real do Home Assistant.

```sh
docker run --rm --network none --tmpfs /work -v "$PWD:/src:ro" \
  --entrypoint sh ghcr.io/home-assistant/home-assistant:2026.12.2 \
  -c 'cp -r /src/custom_components /src/blueprints /work/ && python /src/tests/smoke.py'
```

The smoke test checks entry creation, duplicate prevention, reference buttons, unavailable transmitter, unknown position, timed stop, interruption, service failure, unloading and blueprint validation. No RF or physical travel is tested.

O teste verifica o cadastro, a rejeição de duplicatas, os botões de referência, o controle desligado, a posição desconhecida, as paradas automática e manual, a falha de envio, o descarregamento e a validação da agenda. Não verifica os sinais RF ou o movimento físico.

## Release / Publicação

- Review the exact file list before publishing. Revise a lista de arquivos antes de publicar.
- Check repository URLs and code owner in the manifest. Confira os links e o mantenedor.
- Use a public repository with a description and topics such as `home-assistant`, `hacs`, `broadlink`, `blinds`. Use um repositório público com descrição e tópicos.
- Validate through HACS as a custom repository on a test system before recommending it for production. Valide a instalação como repositório personalizado em um HA de teste antes do uso em produção.
- Release tag and manifest version must match. Use a mesma versão na publicação e no manifesto.
