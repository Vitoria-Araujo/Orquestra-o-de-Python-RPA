# Import Web Bot
from botcity.web import WebBot, Browser, By

# Import para integrar BotCity Maestro SDK
from botcity.maestro import *

# Import webdriver para o Chrome
from webdriver_manager.chrome import ChromeDriverManager

# Desabilitando os erros caso não estivermos conectados ao Maestro
BotMaestroSDK.RAISE_NOT_CONNECTED = False


def main():
    bot = None
    try:
        # Instanciando o BotMaestroSDK através dos argumentos passados pelo Runner
        maestro = BotMaestroSDK.from_sys_args()
        # Obtendo as informações da execução atual
        execution = maestro.get_execution()

        print(f"Task ID is: {execution.task_id}")
        print(f"Task Parameters are: {execution.parameters}")

        # Instanciando Web Bot
        bot = WebBot()
        bot.headless = False
        bot.browser = Browser.CHROME
        bot.driver_path = ChromeDriverManager().install()

      

        #Capturando o valor do ZIP code a partir dos parâmetros da execução
        zip_code = execution.parameters.get("zip_code")

        # Enviando alerta para o Orchestrator
        maestro.alert(
            task_id=execution.task_id,
            title="Iniciando o processo",
            message=f"O processo de consulta do código postal começou - Zip Code: {zip_code}",
            alert_type=AlertType.INFO
        )


        # Iniciando Browser e abrindo página para consultar o ZIP code
        bot.browse("https://tools.usps.com/zip-code-lookup.htm?citybyzipcode")

        # Obtendo informações sobre o ZIP code passado como parâmetro
        process_zip_code(bot, maestro, execution, zip_code)


    except Exception as error:
        print(error)
        if bot:
            bot.save_screenshot("erro.png")

    finally:
        # Finalizando o Web Browser
        if bot:
            bot.wait(2000)
            bot.stop_browser()

def process_zip_code(bot: WebBot, maestro: BotMaestroSDK, execution: BotExecution, zip_code: str):
    print(f"\n----- Processando o zip code: {zip_code} -----\n")
    # Encontrando o elemento de input
    zipcode_element = bot.find_element("tZip", By.ID)
    # Limpando o input
    zipcode_element.clear()
    # Digitando o ZIP code
    zipcode_element.send_keys(zip_code)
    # Encontrando botão de envio e clicando
    bot.find_element("cities-by-zip-code", By.ID).click()

    # Procurando por erros
    error = bot.find_element("error-message", By.CLASS_NAME, waiting_time=2000, ensure_visible=True)
    if error:
        raise ValueError(error.text)

    # Procurando pelo nome da cidade
    nome_cidade = bot.find_element("recommended-cities", By.CLASS_NAME).text.split("\n")[1:]
    print(f"Nome da cidade: {nome_cidade}")

    # Procurando por outros nomes
    outros_nomes = bot.find_element("other-city-names", By.CLASS_NAME).text.split("\n")[1:]
    print(f"Outros nomes: {outros_nomes}\n")

    # Salvando uma captura de tela dos resultados
    bot.save_screenshot("resultados.png")

    # Voltando à página de busca
    bot.find_element("look-up-another-zip-code-citybyzipcode", By.ID).click()


if __name__ == '__main__':
    main()
