%bcond_with bootstrap

%define ssl_certs_dir %{_sysconfdir}/ssl/certs
%define crt_dir       %{_sysconfdir}/pki/tls/certs

%global __requires_exclude perl
%global _ca_trust_dir       %{_sysconfdir}/pki/ca-trust

Name:           ca-certificates
Version:        1.16.1
Release:        1%{?dist}

Summary:        Utilities for managing CA certificates
Summary(ru):    Утилиты для управления сертификатами CA

License:        MPLv2.0 and MIT and GPLv3+
URL:            https://niceos.ru/packages/%{name}

Source0:        https://github.com/lfs-book/make-ca/archive/refs/tags/v%{version}.tar.gz

# RU: Источники российских доверенных сертификатов (используются подпакетом в %post).
# EN: Russian CA sources (used by the subpackage in %post).
Source1:        https://gu-st.ru/content/lending/russian_trusted_root_ca_pem.crt
Source2:        https://gu-st.ru/content/lending/russian_trusted_sub_ca_pem.crt

# RU: Базовый bundle + вспомогательные файлы.
# EN: Base bundle + helper files.
Source3:        ca-bundle.crt
Source4:        remove-expired-certs.sh
Source5:        pythoncerts.sh

Packager:       NICE SOFT GROUP LLC (ООО "НАЙС СОФТ ГРУПП") 5024245440 <niceos@ncsgp.ru>
Vendor:           NiceSOFT
Distribution:   NiceOS.Core
BugURL:         https://bugs.niceos.ru/
VCS:            https://specs.niceos.ru/rmps/%{name}

BuildRequires:  openssl
BuildRequires:  p11-kit

Requires:       openssl-libs
Requires:       p11-kit
Requires:       nss
Requires:       sed
Requires:       p11-kit-trust
Requires:       /usr/bin/trust
Requires:       /usr/bin/update-ca-trust
Requires:       update-ca-trust

Requires:       %{name}-pki = %{version}-%{release}
Requires(posttrans): /usr/bin/ln

Provides:       %{name}-mozilla = %{version}-%{release}
Provides:       %{name}-pki
Provides:       make-ca

%description
The ca-certificates package provides the tools and baseline certificate bundle
used to validate SSL/TLS connections system-wide. It installs the make-ca
utility, a base CA bundle, and helper scripts to maintain the system trust
store on NiceOS.

%description -l ru
Пакет ca-certificates содержит инструменты и базовый набор корневых сертификатов,
которые используются для проверки подлинности SSL/TLS-соединений в системе.
Он устанавливает утилиту make-ca, базовый CA-bundle и вспомогательные скрипты
для обслуживания системного хранилища доверия в NiceOS.

%package russian-ca
Summary:        Russian trusted root CAs
Summary(ru):    Российские доверенные корневые сертификаты

Requires:       %{name} = %{version}-%{release}
Requires:       openssl
Requires:       p11-kit-trust
Requires:       /usr/bin/update-ca-trust

%description -n %{name}-russian-ca
This subpackage adds Russian trusted CA certificates to the system trust store
by generating OpenSSL trusted PEM files in /etc/ssl/local and running
update-ca-trust. Installation and removal automatically rebuild the trust store.

%description -l ru -n %{name}-russian-ca
Подпакет добавляет российские доверенные сертификаты в системное хранилище доверия
через генерацию OpenSSL trusted PEM-файлов в /etc/ssl/local и последующий
update-ca-trust. Установка и удаление подпакета автоматически пересобирают trust store.

%prep
%autosetup -p1 -n make-ca-%{version}

%build
# RU: Upstream make-ca не модифицируем через cat >>; симлинк создаётся в %posttrans.
# EN: Do not modify upstream make-ca via cat >>; the symlink is created in %posttrans.
:

%install
rm -rf %{buildroot}

# Install make-ca (base)
make install DESTDIR=%{buildroot}

# Base bundle
install -vdm 0755 %{buildroot}%{crt_dir}
install -m 0644 %{SOURCE3} %{buildroot}%{crt_dir}/ca-bundle.crt

# Helper script
install -vdm 0755 %{buildroot}%{_bindir}
install -m 0755 %{SOURCE4} %{buildroot}%{_bindir}/remove-expired-certs.sh

# python cert env hint (ship as config)
install -vdm 0755 %{buildroot}%{_sysconfdir}/profile.d
install -m 0644 %{SOURCE5} %{buildroot}%{_sysconfdir}/profile.d/pythoncerts.sh

# RU: russian-ca: сохраняем исходные сертификаты в ФС, используем их в %post.
# EN: russian-ca: install raw input certs into the filesystem for use in %post.
install -vdm 0755 %{buildroot}%{_datadir}/%{name}/niceos
install -m 0644 %{SOURCE1} %{buildroot}%{_datadir}/%{name}/niceos/russian_trusted_root_ca_pem.crt
install -m 0644 %{SOURCE2} %{buildroot}%{_datadir}/%{name}/niceos/russian_trusted_sub_ca_pem.crt

%post
%systemd_post update-pki.service
%{_bindir}/remove-expired-certs.sh || :
/usr/bin/update-ca-trust || :

%posttrans
ln -sf %{crt_dir}/ca-bundle.crt %{ssl_certs_dir}/ca-certificates.crt || :
rm -f %{_sysconfdir}/pki/anchors/*.p11-kit || :
/usr/sbin/make-ca -g --force >/dev/null 2>&1 || :
/usr/bin/update-ca-trust || :

%postun
/usr/bin/update-ca-trust || :

%post -n %{name}-russian-ca
# RU: Генерируем доверенные PEM в /etc/ssl/local, затем обновляем trust store.
# EN: Generate trusted PEMs in /etc/ssl/local, then rebuild the trust store.
install -d -m 0755 /etc/ssl/local || :

openssl x509 -in %{_datadir}/%{name}/niceos/russian_trusted_root_ca_pem.crt \
  -text -fingerprint -setalias "Russian Trusted Root CA" \
  -addtrust serverAuth -addtrust emailProtection -addtrust codeSigning \
  > /etc/ssl/local/Russian_Trusted_Root_CA.pem

openssl x509 -in %{_datadir}/%{name}/niceos/russian_trusted_sub_ca_pem.crt \
  -text -fingerprint -setalias "Russian Trusted Sub CA" \
  -addtrust serverAuth -addtrust emailProtection -addtrust codeSigning \
  > /etc/ssl/local/Russian_Trusted_Sub_CA.pem

/usr/bin/update-ca-trust || :

%postun -n %{name}-russian-ca
rm -f %{_sysconfdir}/pki/anchors/niceos-russian-trusted-*.p11-kit
/usr/bin/update-ca-trust || :

%files
%defattr(-,root,root)
%{_sysconfdir}/make-ca/CS.txt
%{_sysconfdir}/make-ca/make-ca.conf.dist
%{_sysconfdir}/make-ca/ISRG_Root_X1.pem
%{crt_dir}/ca-bundle.crt
%{_bindir}/remove-expired-certs.sh
%{_libexecdir}/make-ca/copy-trust-modifications
%{_sbindir}/make-ca
%{_mandir}/man8/make-ca.8.gz
%{_libdir}/systemd/system/update-pki.service
%{_libdir}/systemd/system/update-pki.timer
%config(noreplace) %{_sysconfdir}/profile.d/pythoncerts.sh

%files russian-ca
%defattr(-,root,root)
%{_datadir}/%{name}/niceos/russian_trusted_root_ca_pem.crt
%{_datadir}/%{name}/niceos/russian_trusted_sub_ca_pem.crt
# RU: /etc/ssl/local/Russian_Trusted_*.pem создаются в %post, в %files не перечисляем.
# EN: /etc/ssl/local/Russian_Trusted_*.pem are generated in %post, do NOT list them in %files.

%changelog
* Thu Dec 18 2025 Stanislav Belikov <sbelikov@ncsgp.ru> - 1.16.1-1
- Split Russian trusted CAs into ca-certificates-russian-ca subpackage
- Generate /etc/ssl/local/Russian_Trusted_*.pem in %post as trusted PEMs via openssl x509 -addtrust
- Remove generated PEMs in %postun and rebuild trust store
- Add postun hooks for trust store rebuild
* Tue Apr 01 2025 Stanislav Belikov <sbelikov@ncsgp.ru> - 1.16.1-1
- Первая сборка для ca-certificates
