import pygame
import sys
import random

# --- 1. Configurações Iniciais e Cores ---

pygame.init() 

# Configurações de Tela
LARGURA = 800
ALTURA = 600
TELA = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("Ping Pong (Regras Oficiais)")

# Cores
PRETO = (0, 0, 0)
BRANCO = (255, 255, 255)
CINZA = (100, 100, 100) # Cor para a tela de input

# FPS e Clock
FPS = 60
clock = pygame.time.Clock()

# Fontes
fonte_placar = pygame.font.Font(None, 74) 
fonte_mensagem = pygame.font.Font(None, 36) # Reduzida para caber os nomes no placar

# --- 2. Variáveis do Jogo e Estados ---

# Estados do Jogo
ESTADO_INICIO_NOMES = 0
ESTADO_JOGANDO = 1
ESTADO_FIM_JOGO = 2
estado_jogo = ESTADO_INICIO_NOMES # Começa na tela de input

# Variáveis de Nomes e Input
player1_name = ""
player2_name = ""
input_active = 1  # 1: Player 1 input, 2: Player 2 input
current_input_text = ""
nome_max_tamanho = 15

# Posições e Cores da Caixa de Input
COR_CAIXA_INATIVA = CINZA
COR_CAIXA_ATIVA = BRANCO
input_box_p1 = pygame.Rect(LARGURA // 4 - 100, ALTURA // 2 + 50, 200, 40)
input_box_p2 = pygame.Rect(3 * LARGURA // 4 - 100, ALTURA // 2 + 50, 200, 40)


# Placar e Regras
player1_score = 0
player2_score = 0
PONTOS_PARA_VENCER = 11

# Saque
quem_saca = random.choice([1, 2])
contagem_saque = 0
jogo_acabou = False # Esta flag não será mais estritamente necessária, mas mantida por compatibilidade


# --- 3. Variáveis dos Objetos ---

# Raquetes
RAQUETE_LARGURA = 10
RAQUETE_ALTURA = 100
RAQUETE_VELOCIDADE = 8

player1_rect = pygame.Rect(30, ALTURA // 2 - RAQUETE_ALTURA // 2, RAQUETE_LARGURA, RAQUETE_ALTURA)
player2_rect = pygame.Rect(LARGURA - 30 - RAQUETE_LARGURA, ALTURA // 2 - RAQUETE_ALTURA // 2, RAQUETE_LARGURA, RAQUETE_ALTURA)

# Bola
BOLA_TAMANHO = 15
bola_rect = pygame.Rect(LARGURA // 2 - BOLA_TAMANHO // 2, ALTURA // 2 - BOLA_TAMANHO // 2, BOLA_TAMANHO, BOLA_TAMANHO)

bola_vel_x = 0
bola_vel_y = 0


# --- 4. Funções do Jogo ---

def verificar_troca_saque():
    """Verifica e troca o sacador baseado nas regras de 2 pontos (ou 1 ponto no Deuce)."""
    global quem_saca, contagem_saque
    
    # 1. Troca normal (a cada 2 pontos)
    if player1_score < PONTOS_PARA_VENCER - 1 and player2_score < PONTOS_PARA_VENCER - 1:
        if contagem_saque >= 2:
            quem_saca = 3 - quem_saca  # Alterna entre 1 e 2
            contagem_saque = 0
    # 2. Troca no Deuce (10 a 10 ou mais) (a cada 1 ponto)
    elif player1_score >= PONTOS_PARA_VENCER - 1 or player2_score >= PONTOS_PARA_VENCER - 1:
        if contagem_saque >= 1:
            quem_saca = 3 - quem_saca
            contagem_saque = 0


def reset_bola():
    """Reseta a bola para o centro e define a direção baseada em quem saca."""
    global bola_vel_x, bola_vel_y
    
    bola_rect.x = LARGURA // 2 - BOLA_TAMANHO // 2
    bola_rect.y = ALTURA // 2 - BOLA_TAMANHO // 2
    
    # Velocidade da bola (ajustada para 4)
    velocidade_base = 4 
    
    # A bola sai da raquete do sacador (para a direção do recebedor)
    if quem_saca == 1:
        bola_vel_x = velocidade_base
    else: # quem_saca == 2
        bola_vel_x = -velocidade_base
        
    # Sorteia a direção vertical (para cima ou para baixo)
    bola_vel_y = velocidade_base * random.choice([-1, 1])
    
    pygame.time.delay(500) 


def mover_bola():
    """Atualiza a posição da bola e verifica pontos/limites."""
    global bola_vel_x, bola_vel_y, player1_score, player2_score, contagem_saque, estado_jogo
    
    bola_rect.x += bola_vel_x
    bola_rect.y += bola_vel_y
    
    # Colisão com o topo/base
    if bola_rect.top <= 0 or bola_rect.bottom >= ALTURA:
        bola_vel_y *= -1
    
    # Ponto para Player 2 (Bola sai pela esquerda)
    if bola_rect.left <= 0:
        player2_score += 1
        contagem_saque += 1
        verificar_vitoria()
        verificar_troca_saque()
        if estado_jogo == ESTADO_JOGANDO:
            reset_bola()
        
    # Ponto para Player 1 (Bola sai pela direita)
    if bola_rect.right >= LARGURA:
        player1_score += 1
        contagem_saque += 1
        verificar_vitoria()
        verificar_troca_saque()
        if estado_jogo == ESTADO_JOGANDO:
            reset_bola()


def colisao_raquetes():
    """Verifica a colisão com as raquetes e inverte a direção da bola."""
    global bola_vel_x
    
    # Aumenta a velocidade da bola levemente a cada rebatida (opcional, para dar mais emoção)
    FATOR_AUMENTO_VEL = 1.05 
    
    # Colisão com a Raquete Esquerda (Player 1)
    if bola_rect.colliderect(player1_rect) and bola_vel_x < 0:
        bola_vel_x *= -FATOR_AUMENTO_VEL
            
    # Colisão com a Raquete Direita (Player 2)
    if bola_rect.colliderect(player2_rect) and bola_vel_x > 0:
        bola_vel_x *= -FATOR_AUMENTO_VEL


def mover_raquetes(keys):
    """Lê o input do teclado e move as raquetes."""
    
    # Movimentação do Player 1 (Teclas W e S)
    if keys[pygame.K_w]:
        player1_rect.y -= RAQUETE_VELOCIDADE
    if keys[pygame.K_s]:
        player1_rect.y += RAQUETE_VELOCIDADE
        
    # Movimentação do Player 2 (Teclas Seta Cima e Seta Baixo)
    if keys[pygame.K_UP]:
        player2_rect.y -= RAQUETE_VELOCIDADE
    if keys[pygame.K_DOWN]:
        player2_rect.y += RAQUETE_VELOCIDADE
        
    # Limita as raquetes
    player1_rect.top = max(player1_rect.top, 0)
    player1_rect.bottom = min(player1_rect.bottom, ALTURA)
    player2_rect.top = max(player2_rect.top, 0)
    player2_rect.bottom = min(player2_rect.bottom, ALTURA)


def verificar_vitoria():
    """Verifica se algum jogador atingiu 11 pontos com 2 de vantagem e muda o estado."""
    global estado_jogo, jogo_acabou
    
    # Verifica a condição de vitória: 11 pontos E 2 de vantagem (ou mais)
    if (player1_score >= PONTOS_PARA_VENCER and player1_score >= player2_score + 2):
        estado_jogo = ESTADO_FIM_JOGO
        jogo_acabou = True
        
    elif (player2_score >= PONTOS_PARA_VENCER and player2_score >= player1_score + 2):
        estado_jogo = ESTADO_FIM_JOGO
        jogo_acabou = True

def exibir_mensagem_vitoria(mensagem):
    """Exibe a mensagem de vitória na tela."""
    texto = fonte_placar.render(mensagem, True, BRANCO)
    retangulo_texto = texto.get_rect(center=(LARGURA // 2, ALTURA // 2))
    TELA.blit(texto, retangulo_texto)


def desenhar_elementos():
    """Desenha todos os objetos na tela (raquetes, bola, placar e nomes)."""
    
    # Desenha as raquetes
    pygame.draw.rect(TELA, BRANCO, player1_rect)
    pygame.draw.rect(TELA, BRANCO, player2_rect)
    
    # Desenha a bola apenas se não for FIM_JOGO
    if estado_jogo != ESTADO_FIM_JOGO:
        pygame.draw.ellipse(TELA, BRANCO, bola_rect)
    
    # Desenha a linha divisória do centro
    pygame.draw.aaline(TELA, BRANCO, (LARGURA // 2, 0), (LARGURA // 2, ALTURA))
    
    # Desenha o Placar
    texto_score1 = fonte_placar.render(str(player1_score), True, BRANCO)
    texto_score2 = fonte_placar.render(str(player2_score), True, BRANCO)
    
    TELA.blit(texto_score1, (LARGURA // 2 - 70, 20))
    TELA.blit(texto_score2, (LARGURA // 2 + 40, 20))
    
    # Desenha Nomes dos Jogadores
    nome1_usar = player1_name if player1_name else "PLAYER 1"
    nome2_usar = player2_name if player2_name else "PLAYER 2"
    
    nome1_surf = fonte_mensagem.render(nome1_usar.upper(), True, BRANCO)
    nome2_surf = fonte_mensagem.render(nome2_usar.upper(), True, BRANCO)
    
    # Posiciona os nomes acima do placar
    TELA.blit(nome1_surf, (LARGURA // 4 - nome1_surf.get_width() // 2, 80))
    TELA.blit(nome2_surf, (3 * LARGURA // 4 - nome2_surf.get_width() // 2, 80))

    # Indica quem está sacando
    if estado_jogo == ESTADO_JOGANDO:
        tamanho_indicador = 15
        if quem_saca == 1:
            # Desenha o indicador acima do nome do sacador
            pygame.draw.circle(TELA, BRANCO, (LARGURA // 4, 70), tamanho_indicador // 3)
        else:
            pygame.draw.circle(TELA, BRANCO, (3 * LARGURA // 4, 70), tamanho_indicador // 3)

def desenhar_tela_input():
    """Desenha a tela de entrada de nomes."""
    global current_input_text

    TELA.fill(PRETO)
    
    titulo = fonte_placar.render("Ping Pong: Nomes", True, BRANCO)
    TELA.blit(titulo, (LARGURA // 2 - titulo.get_width() // 2, ALTURA // 4))

    # Textos de Prompt
    prompt1_text = fonte_mensagem.render("JOGADOR 1:", True, BRANCO)
    prompt2_text = fonte_mensagem.render("JOGADOR 2:", True, BRANCO)
    TELA.blit(prompt1_text, (LARGURA // 4 - prompt1_text.get_width() // 2, input_box_p1.y - 40))
    TELA.blit(prompt2_text, (3 * LARGURA // 4 - prompt2_text.get_width() // 2, input_box_p2.y - 40))

    # Lógica de Desenho das Caixas de Input
    
    cor_p1 = COR_CAIXA_ATIVA if input_active == 1 else COR_CAIXA_INATIVA
    pygame.draw.rect(TELA, cor_p1, input_box_p1, 2)
    
    cor_p2 = COR_CAIXA_ATIVA if input_active == 2 else COR_CAIXA_INATIVA
    pygame.draw.rect(TELA, cor_p2, input_box_p2, 2)
    
    # Texto dentro da caixa ativa (com cursor)
    if input_active == 1:
        # P1 Ativo, P2 Inativo
        texto_p1_surf = fonte_mensagem.render(current_input_text + "|", True, BRANCO)
        TELA.blit(texto_p1_surf, (input_box_p1.x + 5, input_box_p1.y + 10))
        texto_p2_surf = fonte_mensagem.render(player2_name, True, CINZA)
        TELA.blit(texto_p2_surf, (input_box_p2.x + 5, input_box_p2.y + 10))
        
    elif input_active == 2:
        # P2 Ativo, P1 Inativo
        texto_p2_surf = fonte_mensagem.render(current_input_text + "|", True, BRANCO)
        TELA.blit(texto_p2_surf, (input_box_p2.x + 5, input_box_p2.y + 10))
        texto_p1_surf = fonte_mensagem.render(player1_name, True, CINZA)
        TELA.blit(texto_p1_surf, (input_box_p1.x + 5, input_box_p1.y + 10))

    # Instruções
    instrucao_surf = fonte_mensagem.render("Pressione ENTER para confirmar o nome.", True, BRANCO)
    TELA.blit(instrucao_surf, (LARGURA // 2 - instrucao_surf.get_width() // 2, ALTURA - 100))

# --- 5. O Game Loop Principal ---

# reset_bola() # Comentado: A bola só reseta após a entrada de nomes

jogo_rodando = True
while jogo_rodando:
    
    # --- A) Loop de Eventos ---
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            jogo_rodando = False
            
        # Lógica de Input de Nomes (apenas no estado de input)
        if estado_jogo == ESTADO_INICIO_NOMES:
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_RETURN:
                    # Confirmação do Nome
                    if input_active == 1:
                        player1_name = current_input_text if current_input_text else "Player 1"
                        current_input_text = ""
                        input_active = 2 
                    elif input_active == 2:
                        player2_name = current_input_text if current_input_text else "Player 2"
                        input_active = 0 
                        estado_jogo = ESTADO_JOGANDO # Inicia o jogo
                        reset_bola() # Inicializa a bola após nomes
                        
                elif evento.key == pygame.K_BACKSPACE:
                    current_input_text = current_input_text[:-1]
                else:
                    # Adiciona caractere se for digitável e não exceder o limite
                    if len(current_input_text) < nome_max_tamanho and (evento.unicode.isalnum() or evento.unicode == ' '):
                         current_input_text += evento.unicode
                         current_input_text = current_input_text.strip() # Remove espaços extras nas bordas


    # --- B) Lógica do Jogo (Apenas no estado JOGANDO) ---
    if estado_jogo == ESTADO_JOGANDO:
        keys = pygame.key.get_pressed()
        mover_raquetes(keys)
        mover_bola()
        colisao_raquetes()
    
    # --- C) Desenhar na Tela ---
    TELA.fill(PRETO)
    
    if estado_jogo == ESTADO_INICIO_NOMES:
        desenhar_tela_input()
        
    elif estado_jogo == ESTADO_JOGANDO or estado_jogo == ESTADO_FIM_JOGO:
        desenhar_elementos()
        
        # Se o jogo acabou, desenha a mensagem de vitória por cima
        if estado_jogo == ESTADO_FIM_JOGO:
            # Determina o nome do vencedor para a mensagem
            vencedor = player1_name if player1_score > player2_score else player2_name
            vencedor_nome = vencedor if vencedor else ("PLAYER 1" if player1_score > player2_score else "PLAYER 2")
            exibir_mensagem_vitoria(f"{vencedor_nome.upper()} VENCEU O SET!") 
            
    
    # Atualiza a tela (Pygame precisa de apenas um flip)
    pygame.display.flip()
    
    # Controla o FPS
    clock.tick(FPS)

# --- 6. Finalização ---
pygame.quit()
sys.exit()