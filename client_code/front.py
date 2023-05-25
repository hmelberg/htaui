from ._anvil_designer import frontTemplate
from anvil import *
import anvil.server
import anvil.facebook.auth
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.users
from TreeGui import TreeGui
from MarkovGui import MarkovGui

class front(frontTemplate):
  def __init__(self, **properties):
    # Set Form properties and Data Bindings.
    self.init_components(**properties)

    # Any code you write here will run when the form opens.


    

  def create_decision_tree_click(self, **event_args):
    """This method is called when the button is clicked"""
    self.sign_in_check()
    open_form(TreeGui())

  def create_markov_click(self, **event_args):
    """This method is called when the button is clicked"""
    self.sign_in_check()
    open_form(MarkovGui())


  def sign_in_check(self, **event_args):
    if self.login.text=="Log out":
      anvil.users.logout()
      self.login.text="Log in"
      
    """Check if the person has signed in"""
    user = anvil.users.get_user()
    #print('user', user, user['email'])
    if user is None:
      c = confirm("""In order to use DecisionSupport, you need to sign in.
      
                  This means the models you make are private and can be stored and accessed by you. 
                  
                  We will never sell or give out usernames.""")
      c
      if c:
        anvil.users.login_with_form()
        self.login.text="Log out"

      else:
        open_form('front')
      

  def button_1_click(self, **event_args):
    """This method is called when the button is clicked"""
    anvil.server.call('coortest')

  def sign_in_btn_click(self, **event_args):
    self.sign_in_check()












