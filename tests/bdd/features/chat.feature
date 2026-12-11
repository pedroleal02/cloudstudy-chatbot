Feature: Chat com o Tutor Virtual
  Como estudante autenticado
  Quero fazer perguntas dentro de um notebook
  Para receber respostas fundamentadas com citações aos meus materiais

  Scenario: Enviar pergunta e visualizar resposta com citações e fontes
    Given que estou autenticado como "ana@exemplo.com"
    And possuo os seguintes notebooks cadastrados:
      | id                         | nome                  | descricao   |
      | 01JD5ZK3Q8X7M2N4P6R8T0V2WA | Sistemas Operacionais | Aulas de SO |
    And o notebook "01JD5ZK3Q8X7M2N4P6R8T0V2WA" possui 0 documentos
    And o tutor responderá com "Um deadlock ocorre quando processos aguardam recursos entre si [1]." e fonte "processos.pdf" com trecho "Condições de Coffman para deadlock."
    When acesso o CloudStudy
    And abro o notebook "Sistemas Operacionais"
    And envio a pergunta "O que é deadlock?"
    Then devo visualizar minha mensagem "O que é deadlock?" no chat
    And devo visualizar a resposta do tutor contendo "Um deadlock ocorre quando processos aguardam recursos entre si"
    And devo visualizar a fonte "processos.pdf" nas referências da resposta

  Scenario: Iniciar nova conversa limpa as mensagens do chat
    Given que estou autenticado como "ana@exemplo.com"
    And possuo os seguintes notebooks cadastrados:
      | id                         | nome                  | descricao   |
      | 01JD5ZK3Q8X7M2N4P6R8T0V2WA | Sistemas Operacionais | Aulas de SO |
    And o notebook "01JD5ZK3Q8X7M2N4P6R8T0V2WA" possui 0 documentos
    And o tutor responderá com "Thread é a menor unidade de execução [1]." e fonte "processos.pdf" com trecho "Threads compartilham espaço de endereçamento."
    When acesso o CloudStudy
    And abro o notebook "Sistemas Operacionais"
    And envio a pergunta "O que é thread?"
    And clico em "Nova conversa"
    Then o chat deve exibir o estado inicial vazio

  Scenario: Exibir erro amigável quando a API falha ao responder
    Given que estou autenticado como "ana@exemplo.com"
    And possuo os seguintes notebooks cadastrados:
      | id                         | nome                  | descricao   |
      | 01JD5ZK3Q8X7M2N4P6R8T0V2WA | Sistemas Operacionais | Aulas de SO |
    And o notebook "01JD5ZK3Q8X7M2N4P6R8T0V2WA" possui 0 documentos
    And o tutor retornará erro 500 ao responder
    When acesso o CloudStudy
    And abro o notebook "Sistemas Operacionais"
    And envio a pergunta "O que é paginação?"
    Then devo visualizar uma mensagem de erro no chat
