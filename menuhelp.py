def tab(pg,n):
    "Open the 3-line menu and pick section n (0-7)."
    if pg.is_hidden('#tabs'): pg.click('#menuBtn')
    pg.locator('#tabs button').nth(n).click()
    assert pg.is_hidden('#tabs'),'menu should close after choosing'
