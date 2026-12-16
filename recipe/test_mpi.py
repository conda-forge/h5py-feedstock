import os
import tempfile

import h5py
from mpi4py import MPI


comm = MPI.COMM_WORLD
assert comm.size == 2
path = None
if comm.rank == 0:
    fd, path = tempfile.mkstemp(suffix=".h5")
    os.close(fd)
path = comm.bcast(path, root=0)

with h5py.File(path, "w", driver="mpio", comm=comm) as f:
    dataset = f.create_dataset("ranks", (comm.size,), dtype="i")
    dataset[comm.rank] = comm.rank

with h5py.File(path, "r", driver="mpio", comm=comm) as f:
    assert f["ranks"][:].tolist() == list(range(comm.size))

comm.Barrier()
if comm.rank == 0:
    os.remove(path)
