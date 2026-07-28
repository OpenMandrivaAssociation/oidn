%define major 2
%define libname %mklibname oidn
%define devname %mklibname oidn -d
%define oname OpenImageDenoise

# requires hip / rocm-runtime >= 6.4.2 for AMD GPU support enablement
# our rocm stack is out of date just now.
%bcond hip 0
%bcond oiio_apps 1

Name:		oidn
Version:	2.5.0
Release:	2
Summary:	Intel Open Image Denoise library
License:	Apache-2.0
Group:		Development/C and C++
URL:		https://www.openimagedenoise.org/
#	repo	https://github.com/RenderKit/oidn
Source0:	https://github.com/RenderKit/oidn/releases/download/v%{version}/%{name}-%{version}.src.tar.gz

BuildSystem:	cmake
BuildOption(prep):	-p1
BuildOption:	-DCMAKE_VERBOSE_MAKEFILE:BOOL=TRUE
%if %{with hip}
BuildOption:	-DOIDN_DEVICE_HIP:BOOL=ON
BuildOption:	-DROCM_PATH:PATH="%{_libdir}"
BuildOption:	-DOIDN_DEVICE_HIP_COMPILER:PATH="%{_bindir}/hipcc"
%endif
%if %{with oiio_apps}
BuildOption:	-DOIDN_APPS_OPENIMAGEIO:BOOL=ON
%endif

BuildRequires:	chrpath
BuildRequires:	cmake(ispcrt)
BuildRequires:	help2man
BuildRequires:	ispc
BuildRequires:	ninja
BuildRequires:	OpenImageIO
BuildRequires:	pkgconfig(OpenImageIO)
BuildRequires:	pkgconfig(python)
BuildRequires:	pkgconfig(tbb)
%if %{with hip}
BuildRequires:	cmake(hip)
BuildRequires:	rocm-runtime
%endif

# OIDN is only supported by upstream on x86_64 and aarch64,
# for sys requirements see https://github.com/RenderKit/oidn#system-requirements
ExclusiveArch:	znver1 x86_64 aarch64


%description
Intel Open Image Denoise is an open source library of high-performance,
high-quality denoising filters for images rendered with ray tracing.

%package -n %{libname}
Summary:	Libraries for %{name}
Group:		System/Libraries

%description -n %{libname}
%{libname} contains the shared libraries for %{name}


%package -n %{devname}
Summary:	Development files for %{name}
Group:		Development/C and C++
Requires:	%{libname} = %{EVRD}

%description -n %{devname}
Development files (Headers etc.) for %{name} and for applications
that use %{name}.

%package docs
Summary:	Documentation for %{name}
Requires:	%{libname} = %{EVRD}
BuildArch:	noarch

%description docs
The %{name}-docs package contains documentation for %{name}.

%install -a
# Generate and install man pages.
install -d '%{buildroot}%{_mandir}/man1'
for cmd in %{buildroot}%{_bindir}/*
do
	LD_LIBRARY_PATH='%{buildroot}%{_libdir}' \
	help2man \
		--no-info --no-discard-stderr --version-string='%{version}' \
		--output="%{buildroot}%{_mandir}/man1/$(basename "${cmd}").1" \
		"${cmd}"
done

# Remove rpath
chrpath --delete %{buildroot}%{_bindir}/%{name}{Denoise,Test,Benchmark}
chrpath --delete %{buildroot}%{_libdir}/libOpenImageDenoise{,_core,_device_cpu}.so.*
%if %{with hip}
chrpath --delete %{buildroot}%{_libdir}/libOpenImageDenoise_device_hip.so.*
%endif

# Remove duplicated documentation
rm -rf %{buildroot}%{_docdir}/OpenImageDenoise

%files
%doc CHANGELOG.md README.md readme.pdf
%license LICENSE.txt third-party-programs*.txt
%{_bindir}/%{name}{Denoise,Test,Benchmark}
%{_mandir}/man1/%{name}{Denoise,Test,Benchmark}.1*

%files -n %{libname}
%{_libdir}/libOpenImageDenoise{,_core,_device_cpu}.so.%{major}
%{_libdir}/libOpenImageDenoise{,_core,_device_cpu}.so.%{version}
%if %{with hip}
%{_libdir}/libOpenImageDenoise_device_hip.so.%{version}
%endif

%files -n %{devname}
%{_includedir}/%{oname}
%{_libdir}/lib%{oname}.so
%{_libdir}/cmake/%{oname}-%{version}/*.cmake

%files docs
%doc README.md readme.pdf
