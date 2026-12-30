import copy
from typing import Any

from django.urls import reverse
from rest_framework import serializers


class BaseSerializerMetaClass(serializers.SerializerMetaclass):
    @staticmethod
    def _is_list_of_strings(x):
        return isinstance(x, (list, tuple)) and all(isinstance(y, str) for y in x)

    @staticmethod
    def _is_extra_kwargs(x):
        return isinstance(x, dict) and all(isinstance(k, str) and isinstance(v, dict) for k, v in x.items())

    @classmethod
    def _update_meta(cls, base, meta, other=None):
        for attr in dir(other):
            if attr.startswith('_'):
                continue
            val = getattr(other, attr)
            meta_val = getattr(meta, attr, None)
            # Special handling for lists/tuples of strings (field names).
            if cls._is_list_of_strings(val) and cls._is_list_of_strings(meta_val or []):
                meta_val = meta_val or []
                new_vals = []
                except_vals = []
                if base:  # Merge values from all bases.
                    new_vals.extend([x for x in meta_val])
                for v in val:
                    if not base and v == '*':  # Inherit all values from previous base(es).
                        new_vals.extend([x for x in meta_val])
                    elif not base and v.startswith('-'):  # Except these values.
                        except_vals.append(v[1:])
                    else:
                        new_vals.append(v)
                val = []
                for v in new_vals:
                    if v not in except_vals and v not in val:
                        val.append(v)
                val = tuple(val)
            # Merge extra_kwargs dicts from base classes.
            elif cls._is_extra_kwargs(val) and cls._is_extra_kwargs(meta_val or {}):
                meta_val = meta_val or {}
                new_val = {}
                if base:
                    for k, v in meta_val.items():
                        new_val[k] = copy.deepcopy(v)
                for k, v in val.items():
                    new_val.setdefault(k, {}).update(copy.deepcopy(v))
                val = new_val
            # Any other values are copied in case they are mutable objects.
            else:
                val = copy.deepcopy(val)
            setattr(meta, attr, val)

    def __new__(cls, name, bases, attrs):
        meta = type('Meta', (object,), {})
        for base in bases[::-1]:
            cls._update_meta(base, meta, getattr(base, 'Meta', None))
        cls._update_meta(None, meta, attrs.get('Meta', meta))
        attrs['Meta'] = meta
        return super(BaseSerializerMetaClass, cls).__new__(cls, name, bases, attrs)


class BaseSerializer(serializers.ModelSerializer, metaclass=BaseSerializerMetaClass):
    # Force Read-Only
    created_by = serializers.SerializerMethodField()
    created = serializers.SerializerMethodField()
    modified_by = serializers.SerializerMethodField()
    modified = serializers.SerializerMethodField()

    related = serializers.SerializerMethodField("_get_related")

    class Meta:
        fields = ("id", "related", "created_by", "created", "modified_by", "modified")

    def get_created_by(self, obj):
        return obj.created_by

    def get_created(self, obj):
        return obj.created

    def get_modified_by(self, obj):
        return obj.modified_by

    def get_modified(self, obj):
        return obj.modified

    def reverse(self, *args: Any, **kwargs: Any) -> str:
        return reverse(*args, **kwargs)

    def _get_related(self, obj):
        return {} if obj is None else self.get_related(obj)
