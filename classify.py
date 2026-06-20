def classify(app_name, window_title=""):
    """
    По имени программы возвращает категорию.
    app_name — например 'chrome.exe'
    window_title — заголовок окна (пока можно не использовать)
    """

    p = (app_name or "").lower()

    if "cs2" in p or "steam" in p:
        return "Игры"
    if "discord" in p:
        return "Discord"
    if "chrome" in p or "msedge" in p or "firefox" in p:
        return "Браузер"
    if "code" in p or "pycharm" in p:
        return "Кодинг"
    if "spotify" in p:
        return "Музыка"

    return "Другое"