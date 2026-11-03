"""Percurso opcional contra o Streamlit em execução. Cria uma sessão de demonstração."""

import os
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


URL = os.environ.get("A3_TEST_URL", "http://127.0.0.1:8501")
CAPTURAS = Path("tmp/capturas")


def testar_menu(pagina, largura):
    pagina.goto(URL)
    titulo = pagina.get_by_role("heading", name="Cadastro e risco", exact=True)
    expect(titulo).to_be_visible()
    abrir = pagina.get_by_role("button", name="Expand sidebar")
    fechar = pagina.get_by_role("button", name="Collapse sidebar")
    expect(pagina.locator(".pulseira").first).to_be_visible()
    if largura >= 800:
        pagina.locator('[data-testid="stSidebar"]').hover(position={"x": 80, "y": 30})
        fechar.click()
    expect(abrir).to_be_visible()
    assert abrir.bounding_box()["height"] >= 44
    abrir.focus()
    abrir.press("Enter")
    expect(fechar).to_be_visible()
    pagina.get_by_role("button", name="Fila de espera", exact=True).click()
    if largura < 800 and fechar.is_visible():
        fechar.click()
    expect(pagina.get_by_role("heading", name="Fila de espera", exact=True)).to_be_visible()
    if fechar.is_visible():
        fechar.click()
    abrir.click()
    pagina.get_by_role("button", name="Cadastro e risco", exact=True).click()
    if largura < 800 and fechar.is_visible():
        fechar.click()
    expect(titulo).to_be_visible()
    expect(pagina.locator(".pulseira")).to_have_count(5)
    assert pagina.request.get(URL + "/app/static/pulseiras.jpg").headers["content-type"].startswith("image/jpeg")
    assert pagina.evaluate("document.documentElement.scrollWidth <= innerWidth")
    pagina.screenshot(path=CAPTURAS / f"cadastro-{largura}.png", animations="disabled")
    print(f"{largura}px: menu reaberto, teclado, navegação e pulseiras OK.", flush=True)


def testar_atendimento(pagina):
    pagina.get_by_role("button", name="Sim, emergência imediata").click()
    pagina.get_by_label("Responsável pelo encaminhamento").fill("Equipe de demonstração")
    pagina.get_by_role("button", name="Encaminhar emergência agora").click()
    expect(pagina.get_by_role("heading", name="Atendimentos", exact=True)).to_be_visible()
    pagina.get_by_role("button", name="Finalizar atendimento").click()
    pagina.get_by_role("button", name="Confirmar finalização").click()
    expect(pagina.get_by_text("Observação de encerramento: informe de 1 a 2000 caracteres.")).to_be_visible()
    descricao = "Paciente consultado, atestado e laudo entregues."
    pagina.get_by_role("textbox", name="Descrição da finalização", exact=True).fill(descricao)
    pagina.get_by_role("button", name="Confirmar finalização").click()
    pagina.get_by_role("button", name="Histórico e SQL", exact=True).click()
    expect(pagina.get_by_text(descricao, exact=True)).to_be_visible()
    print("P1, descrição vazia bloqueada, conclusão e leitura no histórico OK.", flush=True)


if __name__ == "__main__":
    CAPTURAS.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as ferramenta:
        navegador = ferramenta.chromium.launch(channel="chrome" if os.name == "nt" else None)
        for largura in [1440, 390, 325]:
            pagina = navegador.new_page(viewport={"width": largura, "height": 900}, reduced_motion="reduce")
            falhas = []
            pagina.on("pageerror", lambda erro: falhas.append(str(erro)))
            testar_menu(pagina, largura)
            if largura == 1440:
                testar_atendimento(pagina)
            assert not falhas, falhas
            pagina.close()
        navegador.close()
