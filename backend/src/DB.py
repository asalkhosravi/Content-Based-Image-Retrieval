# -*- coding: utf-8 -*-

from __future__ import print_function

import pandas as pd
import os

# Get the directory where this script is located
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
# Go up one level to get the backend directory
BACKEND_DIR = os.path.dirname(SCRIPT_DIR)
DB_dir = os.path.join(BACKEND_DIR, 'database')
DB_csv = os.path.join(BACKEND_DIR, 'data.csv')


class Database(object):

  def __init__(self):
    # Delete existing data.csv if it exists to force regeneration
    if os.path.exists(DB_csv):
      os.remove(DB_csv)
    self._gen_csv()
    self.data = pd.read_csv(DB_csv)
    self.classes = set(self.data["cls"])
    print(f"Database initialized with {len(self.data)} images and classes: {self.classes}")

  def _gen_csv(self):
    if os.path.exists(DB_csv):
      return
    with open(DB_csv, 'w', encoding='UTF-8') as f:
      f.write("img,cls")
      for root, _, files in os.walk(DB_dir, topdown=False):
        # Use os.path.sep instead of hardcoded forward slash
        cls = os.path.basename(root)  # This is a better way to get the directory name
        for name in files:
          if not name.endswith('.jpg'):
            continue
          img = os.path.join(root, name)
          f.write(f"\n{img},{cls}")

  def __len__(self):
    return len(self.data)

  def get_class(self):
    return self.classes

  def get_data(self):
    return self.data


if __name__ == "__main__":
  db = Database()
  data = db.get_data()
  classes = db.get_class()

  print("DB length:", len(db))
  print("Classes:", classes)