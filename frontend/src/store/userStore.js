import { createStore } from "solid-js/store";

const [userState, setUserState] = createStore({
  user: null,
  saldo: null,
  facturas: [],
});

export { userState, setUserState };
