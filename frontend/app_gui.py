import flet as ft

from cliente_api import perguntar

LIMITE_CARACTERES = 80
LARGURA_MAX = 400

def main(page: ft.Page):
    page.title = "Assistente Inteligente"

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

    def mensagem(texto: str, do_usuario: bool) -> ft.Row:
        balao = ft.Container(
            content=ft.Text(texto),
            bgcolor=ft.Colors.BLUE if do_usuario else ft.Colors.GREY_800,
            padding=10,
            border_radius=10,
            width=LARGURA_MAX if len(texto) > LIMITE_CARACTERES else None,
        )
        return ft.Row(
            [balao],
            alignment=ft.MainAxisAlignment.END if do_usuario else ft.MainAxisAlignment.START,
        )
    lista_mensagens = ft.ListView(
        expand=True,
        spacing=10,
        auto_scroll=True,
    )
    lista_mensagens.controls.append(mensagem("Oi, tudo bem?", do_usuario=True))
    lista_mensagens.controls.append(mensagem("Tudo ótimo, como posso ajudar?", do_usuario=False))

    def abrir_configuracoes(e):
        print("ícone de configurações clicado")

    icone_configuracoes = ft.IconButton(
        icon=ft.Icons.SETTINGS,
        on_click=abrir_configuracoes,
    )

    cabecalho = ft.Row(
        [icone_configuracoes],
        alignment=ft.MainAxisAlignment.END,

    )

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

    page.add(
        ft.Column(
            [cabecalho, lista_mensagens, linha_de_envio],
            expand=True,
        )
    )

ft.run(main)