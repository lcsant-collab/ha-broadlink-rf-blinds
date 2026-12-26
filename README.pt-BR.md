<img src="custom_components/broadlink_rf_blinds/brand/icon.png" width="72" alt="RF Blinds">

# BroadLink RF Blinds

[English](README.md) · [Broadlink no Home Assistant](https://www.home-assistant.io/integrations/broadlink/)

Integração comunitária local de persianas RF por tempo de movimento. Cada canal cria uma entidade de persiana e dois botões de referência. Aceita abrir, fechar, parar e escolher a porcentagem. Não exige outra conta nem envia telemetria.

**A posição é estimada.** O envio não confirma o movimento físico. Use motores com fins de curso funcionais, mantenha a área livre e tenha o controle físico de parada em mãos. Se houver perda de sinal, queda de energia ou falha do HA, o motor pode continuar até o fim de curso. Não use para equipamentos que dependam de parada de segurança.

## Comece sem calibrar

Deixe os dois tempos em branco. Abrir, fechar e parar funcionam sem cronômetro. Nesse modo a posição fica desconhecida após o envio, sem parada automática nem detecção de movimento. Pare antes de inverter a direção. Use **Reconfigurar** depois para ativar as porcentagens.

![Exemplo fictício](docs/demo.svg)

- [Painel de exemplo](docs/dashboard.yaml) e [assistente de calibração opcional](docs/calibration.html). Todos os dados dos exemplos são fictícios. Baixe o HTML e abra localmente. O assistente calcula a mediana, sem controlar motores.
- Em Ajudantes → Grupo → Grupo de persianas, reúna os canais para abrir ou fechar juntos. Teste cada canal separadamente. Para porcentagens, prefira escalonar os movimentos.
- O interruptor **Bloqueio de férias** de cada canal impede novos movimentos, inclusive manuais pelo HA. Mantenha essa entidade habilitada. A parada continua disponível. Ativar o bloqueio não interrompe um movimento em curso. O ajudante da agenda afeta apenas aquela agenda.
- A recuperação opcional salva somente a estimativa em repouso no desligamento normal. Após uma interrupção inesperada confira a posição e marque uma referência. Não há retomada automática. Diagnósticos da integração incluem apenas quatro indicadores booleanos.

## Instalação

1. Use o Home Assistant 2026.12 ou posterior e um transmissor RF compatível configurado na integração nativa Broadlink. A entidade de controle deve estar ligada. Modelos apenas infravermelhos não transmitem RF.
2. Copie o endereço do repositório no GitHub. No HACS, abra os três pontos → Repositórios personalizados → cole o endereço → Integração → Adicionar. Procure **BroadLink RF Blinds**, baixe e reinicie o HA. O projeto não faz parte do catálogo padrão.
3. Para instalar manualmente, copie somente a pasta `custom_components/broadlink_rf_blinds` para a pasta `custom_components` da configuração e reinicie.
4. Em Configurações → Dispositivos e serviços → Adicionar integração, procure **BroadLink RF Blinds**. Cadastre uma entrada por canal. Para editar, use Reconfigurar com a persiana parada.

## Aprendizado e calibração

Em Ferramentas do desenvolvedor → Ações, substitua o controle fictício pelo seu e siga as instruções do Broadlink. Repita com `down` e `stop`. Teste os comandos separadamente antes de automatizar.

```yaml
action: remote.learn_command
target:
  entity_id: remote.example
data:
  device: blind_a
  command: up
  command_type: rf
```

Informe o nome de exibição, o controle, o dispositivo aprendido (neste exemplo, `blind_a`) e os três nomes exatos dos comandos. Use um dispositivo aprendido diferente por canal. Não cole códigos brutos. Para habilitar porcentagens, meça três subidas e três descidas completas e informe a mediana de cada sentido em segundos. Comece com compensação zero e ajuste aos poucos conforme o atraso observado ao parar.

## Uso

- 0% significa fechada e 100% aberta. Por padrão, ao iniciar ou reconfigurar, a posição é desconhecida. Confira visualmente e pressione **Marcar fechada** ou **Marcar aberta**. Esses botões não movimentam o motor. Outra opção é concluir um percurso completo. Sincronize novamente após usar o controle físico.
- Com calibração, um percurso completo envia a direção e aguarda o tempo total, mesmo a partir de uma posição intermediária. O motor para pelo próprio fim de curso. De 0% para 50%, com subida de 20 s e compensação de 0,4 s, a parada é enviada após cerca de 9,6 s. O sistema recusa intervalos inferiores a 0,25 s. A espessura do rolo e o atraso do sinal afetam a precisão.
- Pare antes de mudar o destino. Pedidos repetidos para o mesmo destino durante o movimento são ignorados. O envio usa uma fila por controle. Em movimentos parciais, separe os canais pelo tempo de um percurso completo para evitar atrasos na parada.
- Em falha de envio, a posição fica desconhecida, `command_failed` fica verdadeiro e o evento `broadlink_rf_blinds_error` informa `entity_id` e `operation`. Verifique primeiro o motor e depois o controle e os nomes dos comandos. Uma perda de sinal pode passar despercebida.
- A [agenda opcional](blueprints/schedule.yaml) é separada do download do HACS. Copie para `config/blueprints/automation/rf_blinds/schedule.yaml`, recarregue as automações e crie uma por horário. Selecione as persianas e um ajudante do tipo interruptor para férias. A agenda só executa com o ajudante desligado. O controle manual continua disponível. Horários perdidos não são repetidos. Separe os horários de movimentos parciais.

## Privacidade

Os sinais ficam no HA. Ao pedir ajuda, remova dos diagnósticos quaisquer códigos, dados de rede, números de série e imagens pessoais. Nunca envie backups nem a configuração da residência. [Testes e publicação](TESTING.md).
