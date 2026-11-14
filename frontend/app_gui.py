import asyncio
import flet as ft

from cliente_api import buscar_log, iniciar_sincronizacao, perguntar

try:
    from versao import VERSAO
except ImportError:
    VERSAO = "dev"

LIMITE_CARACTERES = 80
LARGURA_MAX = 400
EM_ANDAMENTO = "Sincronização em andamento..."

def main(page: ft.Page):
    page.title = "Assistente Inteligente"
    page.window.alignment = ft.Alignment.CENTER
    tarefa_log = None

    def mensagem(texto: str, do_usuario: bool) -> ft.Row:
        balao = ft.Container(
            content=ft.Text(texto, color=ft.Colors.WHITE, selectable=True),
            bgcolor=ft.Colors.BLUE,
            padding=10,
            border_radius=10,
            width=LARGURA_MAX if len(texto) > LIMITE_CARACTERES else None,
        )
        return ft.Row(
            [balao],
            alignment=ft.MainAxisAlignment.END if do_usuario else ft.MainAxisAlignment.START,
        )

    async def enviar_mensagem(e):
        texto = campo_texto.value.strip()
        if not texto:
            return

        campo_texto.value = ""
        campo_texto.disabled = True
        botao_enviar.disabled = True
        lista_mensagens.controls.append(mensagem(texto, do_usuario=True))
        aguardando = mensagem("Consultando...", do_usuario=False)
        lista_mensagens.controls.append(aguardando)
        page.update()

        resposta, ids_os = await perguntar(texto)

        if ids_os:
            lista_ids = ", ".join(str(id_os) for id_os in ids_os)
            resposta += f"\n\nOS utilizadas: {lista_ids}"

        lista_mensagens.controls.remove(aguardando)
        lista_mensagens.controls.append(mensagem(resposta, do_usuario=False))
        campo_texto.disabled = False
        botao_enviar.disabled = False
        page.update()

    lista_mensagens = ft.ListView(
        expand=True,
        spacing=10,
        auto_scroll=True,
    )
    lista_mensagens.controls.append(mensagem("Olá! Sou o assistente inteligente. Como posso ajudá-lo hoje?", do_usuario=False))

    campo_texto = ft.TextField(
        hint_text="Digite sua dúvida...",
        multiline=True,
        min_lines=1,
        max_lines=5,
        shift_enter=True,
        on_submit=enviar_mensagem,
        expand=True,
    )

    botao_enviar = ft.IconButton(
        icon=ft.Icons.SEND,
        on_click=enviar_mensagem,
    )

    linha_de_envio = ft.Row(
        [campo_texto, botao_enviar],
    )
    aviso_ia = ft.Row(
        [ft.Text("O assistente é uma IA e pode cometer erros.", size=11, opacity=0.6)],
        alignment=ft.MainAxisAlignment.CENTER,
    )

    campo_log = ft.ListView(expand=True, auto_scroll=True, spacing=2)
    texto_status = ft.Text("")

    async def clicar_sincronizar(e):
        botao_sincronizar.disabled = True
        texto_status.value = ""
        page.update()
        status = await iniciar_sincronizacao()
        if status not in ("iniciada", "em_andamento"):
            texto_status.value = status
        page.update()

    async def acompanhar_log():
        ultimo_texto = None
        while True:
            em_andamento, log = await buscar_log()

            texto = log or "Nenhuma sincronização registrada ainda."
            if texto != ultimo_texto:
                campo_log.controls = [
                    ft.Text(linha, size=12, selectable=True) for linha in texto.splitlines()
                ]
                ultimo_texto = texto

            botao_sincronizar.disabled = em_andamento
            if em_andamento:
                texto_status.value = EM_ANDAMENTO
            elif texto_status.value == EM_ANDAMENTO:
                texto_status.value = ""

            page.update()
            await asyncio.sleep(2)

    def abrir_configuracoes(e):
        nonlocal tarefa_log
        tela_chat.visible = False
        tela_config.visible = True
        tarefa_log = page.run_task(acompanhar_log)
        page.update()

    def voltar_ao_chat(e):
        nonlocal tarefa_log
        if tarefa_log:
            tarefa_log.cancel()
            tarefa_log = None
        tela_config.visible = False
        tela_chat.visible = True
        page.update()

    botao_sincronizar = ft.Button(
        content="Sincronizar Manualmente",
        icon=ft.Icons.SYNC,
        on_click=clicar_sincronizar,
    )

    tela_config = ft.Column(
        [
            ft.Row(
                [
                    ft.IconButton(icon=ft.Icons.ARROW_BACK, on_click=voltar_ao_chat),
                    ft.Text("Configurações", size=20),
                ]
            ),
            ft.Row([botao_sincronizar, texto_status]),
            ft.Card(content=ft.Container(content=campo_log, padding=10), expand=True),
            ft.Text(f"Versão {VERSAO}", size=11, opacity=0.6),
        ],
        expand=True,
        visible=False,
    )

    icone_configuracoes = ft.IconButton(
        icon=ft.Icons.SETTINGS,
        on_click=abrir_configuracoes,
    )

    cabecalho = ft.Row(
        [icone_configuracoes],
        alignment=ft.MainAxisAlignment.END,
    )

    tela_chat = ft.Column(
        [cabecalho, lista_mensagens, linha_de_envio, aviso_ia],
        expand=True,
    )

    page.add(tela_chat, tela_config)

if __name__ == "__main__":
    ft.run(main)