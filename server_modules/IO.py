import anvil.facebook.auth
import anvil.google.auth, anvil.google.drive, anvil.google.mail
from anvil.google.drive import app_files
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.users
import anvil.server

import pickle
from datetime import datetime


# This is a server module. It runs on the Anvil server,
# rather than in the user's browser.
#
# To allow anvil.server.call() to call functions here, we mark
# them with @anvil.server.callable.
# Here is an example - you can replace it with your own:
#
# @anvil.server.callable
# def say_hello(name):
#   print("Hello, " + name + "!")
#   return 42
#

@anvil.server.callable
def save_new_model(model, name, user):
  app_tables.model.add_row(user=user, 
                           name=name,content_dict=model, 
                           can_edit=[user], 
                           timestamp=datetime.now())
  
@anvil.server.callable
def save_existing_model(model, name, user):
  existing = app_tables.model.get(can_edit=[user], name=name)
  
  existing.update(user=user, 
                  name=name,
                  content_dict=model, 
                  timestamp=datetime.now())

@anvil.server.callable  
def get_models(user):
  models = app_tables.model.search(can_edit=[user])
  names=[]
  for model in models:
    names.append(model['name'])
  return names     

@anvil.server.callable  
def load_model(user, name):
  model = app_tables.model.search(user=user, name=name)
  for m in model:
    content = m['content_dict']
  #print(user['email'], name, model)
  return content
