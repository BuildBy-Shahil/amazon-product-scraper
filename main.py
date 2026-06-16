from handle_inputs import UserInputs
from data_manager import Manager

manager = Manager()
user_input = UserInputs(manager)
user_input.window.mainloop()