const messages = {
  UPDATE_REQUIRED: [
    "Instale a atualização obrigatória para iniciar uma automação.",
    "Install the required update to start automation.",
    "Instala la actualización obligatoria para iniciar una automatización.",
  ],
  PROFILE_CHANGED: [
    "O perfil foi alterado ou excluído. Abra-o novamente na lista.",
    "The profile changed or was deleted. Reopen it from the list.",
    "El perfil cambió o se eliminó. Vuelve a abrirlo desde la lista.",
  ],
  PROFILE_NAME_TAKEN: [
    "Já existe um perfil com esse nome.",
    "A profile with that name already exists.",
    "Ya existe un perfil con ese nombre.",
  ],
  PROFILE_EMPTY_NAME: [
    "Digite um nome para o perfil.",
    "Enter a profile name.",
    "Introduce un nombre para el perfil.",
  ],
  PICK_TARGET: [
    "Escolha uma janela de destino.",
    "Choose a target window.",
    "Elige una ventana de destino.",
  ],
  PICK_CLOSED: [
    "A janela de destino foi fechada. Escolha outra janela.",
    "The target window closed. Choose another window.",
    "La ventana de destino se cerró. Elige otra ventana.",
  ],
  PICK_FOCUS: [
    "A janela de destino precisa estar em primeiro plano. Tente novamente e ative a janela.",
    "The target window must be in front. Try again and switch to it.",
    "La ventana de destino debe estar en primer plano. Vuelve a intentarlo y actívala.",
  ],
  PICK_FAILED: [
    "Não foi possível abrir o seletor de área. Selecione a janela novamente.",
    "Couldn’t open the area picker. Select the window again.",
    "No se pudo abrir el selector de área. Vuelve a elegir la ventana.",
  ],
  NUMBER_RANGE: [
    "Informe um valor dentro do intervalo permitido.",
    "Enter a value in the allowed range.",
    "Introduce un valor dentro del intervalo permitido.",
  ],
  INVALID_COUNT: [
    "Informe uma quantidade inteira válida.",
    "Enter a valid whole number.",
    "Introduce un número entero válido.",
  ],
  INVALID_AREA: [
    "Marque a área de clique novamente.",
    "Mark the click area again.",
    "Vuelve a marcar el área de clic.",
  ],
  INVALID_PREFS: [
    "Verifique o idioma e o tema escolhidos.",
    "Check the selected language and theme.",
    "Revisa el idioma y el tema seleccionados.",
  ],
  TARGET_MISSING: [
    "A janela de destino está indisponível. Selecione a janela novamente.",
    "The target window is unavailable. Select it again.",
    "La ventana de destino no está disponible. Vuelve a seleccionarla.",
  ],
  INVALID_CONFIG: [
    "Verifique as configurações de mouse e teclado.",
    "Check the mouse and keyboard settings.",
    "Revisa los ajustes del ratón y del teclado.",
  ],
  LOCK_CONFIRM: [
    "Marque uma área e confirme a trava com F9 disponível.",
    "Mark an area and confirm the lock with F9 available.",
    "Marca un área y confirma el bloqueo con F9 disponible.",
  ],
  EMPTY_KEYS: [
    "Adicione uma tecla à sequência.",
    "Add a key to the sequence.",
    "Añade una tecla a la secuencia.",
  ],
  IMPORT_FAILED: [
    "O arquivo precisa ser uma configuração JSON válida do AutoInput.",
    "Choose a valid AutoInput JSON configuration file.",
    "Elige un archivo JSON de configuración válido de AutoInput.",
  ],
  UNKNOWN: [
    "Não foi possível concluir a ação. Tente novamente.",
    "Couldn’t complete the action. Try again.",
    "No se pudo completar la acción. Vuelve a intentarlo.",
  ],
};

export function errorText(code, translate) {
  return translate(
    ...(Object.hasOwn(messages, code) ? messages[code] : messages.UNKNOWN),
  );
}
