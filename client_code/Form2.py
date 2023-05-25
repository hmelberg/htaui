from ._anvil_designer import Form2Template
from anvil import *
import anvil.server
import anvil.facebook.auth
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.users


    
import decision
# anvil.call(anvil_form_selector, "show_payment_panel", pricing_type);
import re

class Form2(Form2Template):

  def __init__(self, **properties):
    # Set Form properties and Data Bindings.
    self.init_components(**properties)

    # Any code you write here will run when the form opens.

  def button_1_click(self, **event_args):
    """This method is called when the button is clicked"""
    #x=getattr(random, 'gamma')(2,3)
    z=re.split("[, \-!?:]+", "Hey, you - what are you doing here!?")
    print(z)
    z=self.call_js('jStat.beta.sample','8', '2')
    print(z)
    
    z=self.call_js('eval', '100*jStat.beta.sample(8,2)')
    print(z)
    
    z=self.call_js('eval_expr','8+2')
    print(z)
    z=self.call_js('a=math.sqrt','16')
    print(z)
#     z=self.call_js('math.eval', '[a=2, a+2]')
#     #print(z)
#     print(z['_data'][1])
#     z=self.call_js('math.eval', "[a=2, a+9]")
#     print(z)
#     z=self.call_js('eval_expr', "[a=2, a+9]")
#     print(z)
    scope={'a':2}
    z=self.call_js('eval_scope_expr','a+2', scope)
    print(z)
    z=self.call_js('math.eval','a+9', scope)
    print(z)
#     z=self.call_js('math.eval','[a+9, a+12, 3]', scope)
#     print(z)
    
    expr=['a+9', 'a+12', '3']
    z=self.call_js('math.eval',expr, scope)
    print(z)
    
#     z=self.call_js('math.eval', '[z=2, z+2]')
#     print(z)
#     z=self.call_js('math.eval','z+2', '{z:2}')[1]
#     print(z)

  def button_2_click(self, **event_args):
    """This method is called when the button is clicked"""
    markov.callingtest()
    

  def button_3_click(self, **event_args):
    """This method is called when the button is clicked"""
    z=decision.text2num('beta(1,20)')
    print(z)

  def button_4_click(self, **event_args):
    """This method is called when the button is clicked"""
    z=anvil.call(MarkovGui, "self.call_js('math.eval')" '2+2')
    #z=get_open_form().call_js('jStat.beta.sample','8', '2')
    print(z)

