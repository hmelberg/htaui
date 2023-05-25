import anvil.facebook.auth
import anvil.google.auth, anvil.google.drive, anvil.google.mail
from anvil.google.drive import app_files
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.users
import anvil.server

#import pickle
import time


@anvil.server.callable
def save_new_model(model, name, user, version, category):
  new_model = app_tables.model.add_row(user=user, 
                           name=name,
                           content_dict=model,
                           version=version,
                           can_edit=[user], 
                           timestamp=time.time(),
                           last_changed = {user : time.time()},
                           category=category)
  model_id = new_model.get_id()
  user = anvil.users.get_user()
  user.update(last_model_id = model_id)
  #print(model_id)
  return model_id

  
@anvil.server.callable
def save_existing_model(model, name, user, version, model_id, category):
  existing = app_tables.model.get_by_id(model_id)
  #last_changed = existing['last_changed']
  last_changed=time.time()
  
  existing.update(user=user, 
                  name=name,
                  content_dict=model, 
                  timestamp=time.time(),
                  last_changed=last_changed,
                  version=version,
                  category=category)
  
  model_id = existing.get_id()
  user = anvil.users.get_user()
  user.update(last_model_id = model_id)

@anvil.server.callable  
def get_models(user, category, time_sort=True):
  models = app_tables.model.search(can_edit=[user], category=category)
  names=[]
  for model in models:
    names.append(model['name'])
  names=list(set(names))
  return names     

@anvil.server.callable  
def get_versions(user, model_name, category):
  versions = app_tables.model.search(can_edit=[user], name=model_name, category=category)
  
  names=[]
  for version in versions:
    text = version['version'] + ' (' + time.ctime(version['timestamp']) +')'
    #text = version['version'] + ' (' + time.ctime(version['timestamp']) +')'
    names.append(text)
  names.sort(key=lambda name: name.rsplit('(',1))
  names.reverse()
  names = [name.rsplit('(', 1) for name in names]
  return names

# @anvil.server.callable  
# def get_version2id_dict(user, model_name, category):
#   versions = app_tables.model.search(can_edit=[user], name=model_name, category=category)
  
#   items={}
#   for version in versions:
#     text = version['version'] + ' (' + time.ctime(version['timestamp'])+')'
#     items[text] = version.get_id()
#     # todo: sort by timestamp
#   return items

@anvil.server.callable  
def get_version2id_list(user, model_name, category):
  versions = app_tables.model.search(can_edit=[user], name=model_name, category=category)
  
  items=[]
  for version in versions:
    text = version['version'] + ' (' + time.ctime(version['timestamp'])+')'
    items.append((text,version.get_id()))
  items.sort(key = lambda v: v[0].rsplit('(',1))
  items.reverse()
  return items

@anvil.server.callable  
def get_row_id(user, model_name, version, category):
  versions = app_tables.model.search(can_edit=[user], name=model_name, version = version, category=category)
  #print(versions)
  version=versions[0]
  #print(version)
  row_id = version.get_id()
  #print(row_id)
  return row_id


@anvil.server.callable  
def load_model(user, name, category):
  model = app_tables.model.search(user=user, name=name, category=category)
  for m in model:
    content = m['content_dict']
  #print(user['email'], name, model)
  return content

# @anvil.server.callable  
# def load_latest_row_by_name(user, name):
#   model = app_tables.model.search(user=user, name=name)
#   for m in model:
#     content = m['content_dict']
#   #print(user['email'], name, model)
#   return content

@anvil.server.callable  
def load_latest_row_by_name(user, name, category):
  versions = get_version2id_list(user=user, model_name=name, category=category)
  row_id = versions[0][1]
  content=load_row_by_id(row_id)
  return content

@anvil.server.callable  
def load_latest_model(user, name, category):
  versions = get_version2id_list(user=user, model_name=name, category=category)
  row_id = versions[0][1]
  content=load_model_by_row_id(row_id)

  return content



@anvil.server.callable  
def load_model_by_row_id(row_id):
  model = app_tables.model.get_by_id(row_id)
  content = model['content_dict']
  return content

@anvil.server.callable  
def load_row_by_id(row_id):
  model = app_tables.model.get_by_id(row_id)
  return model

@anvil.server.callable
def get_last_change(row_id):
  content=None
  existing = app_tables.model.get_by_id(row_id)
  
  #has the model been updated (by others) after your own last update?
  if existing['timestamp']>existing['last_changed'][user]:
    content=self.load_model(user=user, name=name)
  return content
