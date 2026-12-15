import os
import shutil
import time

OK, WARN, FAIL="OK", "WARN", "FAIL"
MB=1024*1024

def human_size(num_bytes):
    for unit in ["B", "KB", "MB", "GB"]:
        if num_bytes<1024:
            return f"{num_bytes:.1f}{unit}"
        num_bytes/=1024
    return f"{num_bytes:.1f} TB"

def make_result(name, status, detail):
    return {"name": name, "status": status, "detail": detail}

class Check:
    registry=[]

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        Check.registry.append(cls)

    def __init__(self, name):
        self.name=name

    def run(self):
        raise NotImplementedError("Subclasses must implement run()")

    def safe_run(self):
        try:
            return self.run()
        except Exception as exc:
            return make_result(self.name, FAIL, f"check crashed: {exc}")

    @classmethod 
    def from_config(cls,config):
        return []

def _status_for_high(value, warn_at, fail_at):
    if value> fail_at:
        return FAIL
    if value> warn_at:
        return WARN
    return OK

def _walk_files(folder):
    for root, _dirs, files in os.walk(folder, onerror=lambda e: None):
        for fname in files:
            path=os.path.join(root, fname)
            try:
                st=os.stat(path)
            except OSError:
                continue 
            yield path, st.st_size, st.st_mtime

class DiskSpaceCheck(Check):
    def __init__(self, path, warn_free_percent, min_free_percent):
        super().__init__(f"Disk space({path})")
        self.path=path
        self.warn_free_percent=warn_free_percent
        self.min_free_percent=min_free_percent

    def run(self):
        usage=shutil.disk_usage(self.path)
        free_pct=usage.free/usage.total*100
        detail=(f"{free_pct:.1f}%free"
                f"({usage.free/1024**3:1f} GB of {usage.total/1024**3:.1f} GB)")
        if free_pct< self.min_free_percent:
            return make_result(self.name, FAIL,
                               f"{detail}, below minimum {self.min_free_percent}%")
        if free_pct< self.warn_free_percent:
            return make_result(self.name, WARN,
                               f"{detail}, below warning level {self.warn_free_percent}%")
        return make_result(self.name, OK, detail)
    
    @classmethod
    def from_config(cls, config):
        return [cls(config["disk_path"],
                    config["warn_free_percent"],
                    config["min_free_percent"])]
class FolderSizeCheck(Check):
    def __init__(self, folder, warn_folder_mb, max_folder_mb):
        super().__init__(f"Folder size ({folder})")
        self.folder=folder
        self.warn_folder_mb=warn_folder_mb
        self.max_folder_mb=max_folder_mb

    def run(self):
        if not os.path.isdir(self.folder):
            return make_result(self.name, FAIL, "folder not found")
        total_mb=sum(size for _p, size, _m in _walk_files(self.folder))/MB
        status=_status_for_high(total_mb, self.warn_folder_mb, self.max_folder_mb)
        limit={OK:"", WARN: f", over warning level {self.warn_folder_mb} MB",
               FAIL: f", over maximum {self.max_folder_mb} MB"}[status]
        return make_result(self.name, status,
                           f"{human_size(total_mb*MB)}{limit}")

    @classmethod
    def from_config(cls, config):
        return [cls(f, config["warn_folder_mb"], config["max_folder_mb"])
                for f in config["folders"]]              

class LargeFileCheck(Check):
    def __init__(self, folder, large_file_mb, max_file_mb, top_n=5):
        super().__init__(f"Largest files({folder})")
        self.folder=folder
        self.large_file_mb=large_file_mb
        self.max_file_mb=max_file_mb
        self.top_n=top_n

    def run(self):
        if not os.path.isdir(self.folder):
            return make_result(self.name, FAIL, "Folder Not Found")
        found=sorted(((size,path) for path, size, _m in _walk_files(self.folder)),
                     reverse=True)[:self.top_n]

        if not found:
            return make_result(self.name, OK, "no files found")
        status=_status_for_high(found[0][0]/MB, self.large_file_mb, self.max_file_mb)
        top="; ".join(f"{human_size(s)} {os.path.basename(p)}" for s, p in found)
        return make_result(self.name, status, f"top {len(found)}: {top}")

    @classmethod
    def from_config(cls, config):
        return [cls(f, config["large_file_mb"], config["max_file_mb"],
                    config.get("top_files", 5))
                for f in config["folders"]]

class ExtensionCountCheck(Check):
    def __init__(self, folder, warn_file_count, max_file_count):
        super().__init__(f"File types ({folder})")
        self.folder=folder
        self.warn_file_count=warn_file_count
        self.max_file_count=max_file_count

    def run(self):
        if not os.path.isdir(self.folder):
            return make_result(self.name, FAIL, "folder not found")
        counts={}
        for path, _s, _m in _walk_files(self.folder):
            ext=os.path.splitext(path)[1].lower() or "(no extension)"
            counts[ext]=counts.get(ext, 0)+1
        total=sum(counts.values())
        top=sorted(counts.items(), key=lambda p: (-p[1], p[0]))[:5]
        summary=", ".join(f":{e} x{n}" for e, n in top) or "no files"
        status=_status_for_high(total, self.warn_file_count, self.max_file_count)
        return make_result(self.name, status, f"{total} files ({summary})")
    
    @classmethod
    def from_config(cls, config):
        return[cls(f, config["warn_file_count"], config["max_file_count"])
               for f in config["folders"]]

class FileAgeCheck(Check):
    def __init__(self, folder, max_age_days):
        super().__init__(f"Backup age ({folder})")
        self.folder = folder
        self.max_age_days = max_age_days

    def run(self):
        if not os.path.isdir(self.folder):
            return make_result(self.name, FAIL, "folder not found")
        newest = max((m for _p, _s, m in _walk_files(self.folder)), default=None)
        if newest is None:
            return make_result(self.name, WARN, "folder has no files")
        age_days = (time.time() - newest) / 86400
        if age_days > self.max_age_days:
            return make_result(self.name, WARN,
                               f"newest file is {age_days:.1f} days old "
                               f"(limit {self.max_age_days})")
        return make_result(self.name, OK, f"newest file is {age_days:.1f} days old")

    @classmethod
    def from_config(cls, config):
        return [cls(f, config["backup_max_age_days"])
                for f in config.get("backup_folders", [])]
    