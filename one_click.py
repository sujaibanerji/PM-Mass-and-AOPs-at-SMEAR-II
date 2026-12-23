"""Automatic default once per kernel; explicit retry and optional later reruns."""
import html
import os
from contextvars import copy_context
from threading import Lock,Thread
import traceback
from urllib.parse import quote
import ipywidgets as widgets
from IPython.display import display,HTML
from launcher import HERE,run
from release_io import configuration

INSTRUCTIONS='The analysis starts automatically. Keep this tab open while it runs, then download the results before closing the session.'

# Re-execution/re-rendering reuses this module. Preserve the controller even
# across explicit module reloads in the same kernel; a new kernel is a new run.
if '_SESSION' not in globals():
    _SESSION=None
    _SESSION_LOCK=Lock()


class Session:
    def __init__(self):
        self.lock=Lock(); self.state='idle'; self.last_historical=False
        self.status=widgets.HTML(value='<p>Starting automatically. Keep this tab open.</p>')
        self.output=widgets.Output()
        self.links=widgets.HTML(value='')
        self.option=widgets.Checkbox(value=False,disabled=True,
            description='Include the earlier r6 analysis in the next run (slower)',
            indent=False,layout=widgets.Layout(width='95%'))
        self.button=widgets.Button(description='Run again',
            disabled=True,layout=widgets.Layout(width='340px'))
        self.advanced=widgets.VBox([self.option,self.button],layout=widgets.Layout(display='none'))
        self.retry=widgets.Button(description='Retry failed run',button_style='warning',
                                  disabled=True,layout=widgets.Layout(display='none'))
        self.button.on_click(lambda _:self.start(self.option.value,'manual'))
        self.retry.on_click(lambda _:self.start(self.last_historical,'retry'))
        self.panel=widgets.VBox([self.status,self.output,self.links,self.retry,self.advanced])

    def start(self,historical=False,source='automatic'):
        with self.lock:
            required={'automatic':'idle','manual':'succeeded','retry':'failed'}[source]
            if self.state!=required:
                return  # Includes already-queued double clicks and re-renders.
            self.state='running'; self.last_historical=bool(historical)
            self.button.disabled=True; self.option.disabled=True; self.retry.disabled=True
            self.advanced.layout.display='none'; self.retry.layout.display='none'
            self.links.value=''
            mode='the revision and the earlier r6 analysis' if historical else 'the revised analysis'
            self.status.value=f'<p><b>Running {mode}.</b> This may take several minutes.</p>'
            self.output.append_stdout('Starting '+mode+'.\n')
        try:
            context=copy_context()
            Thread(target=lambda:context.run(self.execute),daemon=True).start()
        except Exception:
            self.failed()

    def failed(self):
        self.output.append_stderr(traceback.format_exc())
        with self.lock:
            self.status.value=('<p><b>Processing failed.</b> See the log below. No old release or saved-output '
                               'fallback was substituted. After resolving the problem, use Retry failed run. '
                               'Keep this tab open to retry.</p>')
            self.retry.layout.display=''; self.retry.disabled=False
            self.state='failed'

    def execute(self):
        try:
            workers=int(os.environ.get("PAPER_III_WORKERS", "1"))
            folder=run(historical=self.last_historical, workers=workers,
                       progress=lambda line:self.output.append_stdout(str(line)+'\n'))
            rel=folder.relative_to(HERE).as_posix()
            hub=os.environ.get('JUPYTERHUB_SERVICE_PREFIX','/').rstrip('/')
            files=os.environ.get('PAPER_III_FILES',hub+'/files').rstrip('/')
            url=html.escape(files+'/'+quote(rel)+'/',quote=True)
            gallery=(f'<p><a href="{url}results.zip" download><b>Download results.zip</b></a>'
                     f' &nbsp;·&nbsp; <a href="{url}results/verification.json" download>Verification report</a></p>')
            for label in ('1','2','3','4','5','6','7','S1','S2','S3'):
                path=url+'results/figures/figure_'+label
                gallery+=(f'<h3>Figure {label}</h3><a href="{path}.pdf" download>PDF</a> · '
                          f'<a href="{path}.png" download>PNG</a>'
                          f'<img style="display:block;max-width:100%;margin:1em 0" '
                          f'src="{path}.png" alt="Figure {label}">')
            with self.lock:
                self.links.value=gallery
                self.status.value='<p><b>Verification finished.</b> All six input tables and nine current exports agreed with their references.</p>'
                self.advanced.layout.display=''; self.button.disabled=False; self.option.disabled=False
                self.state='succeeded'
        except Exception:
            self.failed()


def show():
    global _SESSION
    config=configuration()
    display(HTML('<p><strong>'+html.escape(config.get('local_revision') or config.get('release_tag') or config['release_id'])+'</strong></p>'
      '<h1>Behavior of aerosol particles during dust- and pollen-affected time periods in southern Finland</h1>'
      '<p><b>'+INSTRUCTIONS+'</b></p>'
      '<p>The run checks both ZIP files, reconstructs the collection measurements from processed hourly '
      'data, repeats the sensitivity analyses and verifies the current tables. Absorption and mass '
      'absorption efficiency use 520 nm. Scattering, mass scattering efficiency and single-scattering '
      'albedo use 550 nm.</p>'
      '<p>Figures 1–4 show the 5th and 95th percentiles. The remaining figures use archived numerical '
      'inputs. Instrument calibration and the earlier r6 analysis are outside the default run.</p>'))
    with _SESSION_LOCK:
        if _SESSION is None:
            _SESSION=Session()
        session=_SESSION
    display(session.panel)
    session.start(False,'automatic')
    return session
