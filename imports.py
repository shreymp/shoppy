from flask import Flask, render_template, redirect, url_for, flash, abort, request
from flask_login import UserMixin, login_user, LoginManager, login_required, current_user, logout_user
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import Column, Integer, String, Float
from flask_bootstrap import Bootstrap
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps